import re
from os.path import expandvars
from pathlib import Path
from typing import List, Union

import bpy

if bpy.app.version < (4, 4, 0):
    from bpy.types import (
        MovieSequence as MovieStrip,
        SoundSequence as SoundStrip,
        MetaSequence as MetaStrip,
        SequencesMeta as StripsMeta
    )
else:
    from bpy.types import MovieStrip, SoundStrip, MetaStrip, StripsMeta

import opentimelineio as otio
from opentimelineio.schema import (
    Clip,
    ImageSequenceReference,
    Stack,
    Timeline,
    Track,
)

from .extensions import extensions

from .addon_compatibility import get_strips


def build_timeline(scene: bpy.types.Scene, timeline: Timeline, ref_dir: Path):
    """Synchronous timeline building.

    :param scene: Blender scene
    :param timeline: OpenTimelineIO Timeline object
    :param ref_dir: Reference directory for resolving relative paths
    """
    sequence_editor = scene.sequence_editor
    seq_ed_strips = get_strips(sequence_editor)

    # Ensure sequence editor
    if not scene.sequence_editor:
        scene.sequence_editor_create()
        sequence_editor = scene.sequence_editor

    # Set scene frame start and end
    scene.frame_start = (
        0 if timeline.global_start_time is None else otio.opentime.to_frames(timeline.global_start_time)
    )
    scene.frame_end = otio.opentime.to_frames(timeline.duration()) + scene.frame_start - 1

    # Build tracks
    for i, track in enumerate(timeline.tracks, 1):
        build_composable(
            seq_ed_strips,
            track,
            ref_dir,
            frame_offset=scene.frame_start,
            channel_index=i,
        )

        # Add track
        sequence_editor.channels[i].name = track.name or f"Track {i}"


def build_composable(
    sequences_stack: List[Union[MetaStrip, MovieStrip, SoundStrip]],
    composable: Union[Stack, Track],
    ref_dir: Path,
    channel_index=1,
    frame_offset=1,
) -> List[Union[MetaStrip, MovieStrip, SoundStrip]]:
    """Build composable (Stack, Track).

    Creates the sequences based on composable.range_in_parent().

    :param sequences_stack: Current sequences stack (meta) to create composable into
    :param composable: Composable to build
    :param ref_dir: Reference directory for resolving relative paths
    :param channel_index: Channel to build composable, defaults to 1
    :param frame_offset: First frame of clip's sequence, defaults to 1
    :return: Created sequences
    """
    created_sequences = []
    created_sequences_count = 0

    for child in composable.find_children(shallow_search=True):
        # Set frame start
        child_range_in_parent = child.range_in_parent()
        frame_start = frame_offset + otio.opentime.to_frames(
            child_range_in_parent.start_time
        )

        if type(child) is Stack:  # Build Stack
            meta = sequences_stack.new_meta(
                child.name,
                channel_index,
                frame_start,
            )

            # Build into VSE
            sequences = build_composable(
                get_strips(meta),
                child,
                ref_dir,
                frame_offset=frame_start,
            )

            # Apply stack attributes to meta
            set_attributes(child, meta)

            # Update sequences to return
            sequences = [meta]

        elif type(child) is Track:  # Build Track
            # Sentinel for Track into Track
            if isinstance(composable, Track):
                print(f"Warning: Track nested directly into another Track: {child}")
                continue

            sequences = build_composable(
                sequences_stack,
                child,
                ref_dir,
                channel_index=channel_index,
                frame_offset=frame_start,
            )

            # Increment channel
            channel_index += 1
        elif type(child) is Clip:  # Build Clip
            sequences = [
                build_clip(
                    sequences_stack,
                    child,
                    composable.kind,
                    ref_dir,
                    channel_index=channel_index,
                    frame_start=frame_start,
                )
            ]

            # Avoid out of RAM
            if created_sequences_count >= 85:
                bpy.ops.sequencer.refresh_all()
                created_sequences_count = 0
            else:
                created_sequences_count += 1

        else:
            sequences = []

        # Keep new sequences
        created_sequences.extend([seq for seq in sequences if seq])

    return created_sequences


def build_clip(
    sequences_stack: bpy.types.StripsMeta,
    clip: Clip,
    kind: str,
    ref_dir: Path,
    channel_index=1,
    frame_start=1,
) -> Union[MetaStrip, MovieStrip, SoundStrip]:
    """Create clip into a sequence.

    Allows to force sound loading from movie file:
    ``if track.kind == Audio`` all movie files will be loaded as sound sequences.

    For image sequences, place holder are used by default when frames are missing.

    :param sequences_stack:
    :param clip: Clip to create into VSE
    :param kind: Way to load the media: Video or Audio
    :param ref_dir: Reference directory for resolving relative paths
    :param channel_index: Channel to create the clip's sequence to, defaults to 1
    :param frame_start: First frame of clip's sequence, defaults to 1
    :return: Created sequence
    """
    media_reference = clip.media_reference

    # Image sequence
    if type(media_reference) is ImageSequenceReference:
        sequence_directory = Path(expandvars(media_reference.target_url_base))

        # Check for relative path
        if not sequence_directory.is_absolute():
            sequence_directory = ref_dir.joinpath(sequence_directory).resolve()

        # Get image files
        image_files = sorted(
            sequence_directory.glob(
                f"{media_reference.name_prefix}*{media_reference.name_suffix}"
            )
        )

        # Create images sequence
        sequence = sequences_stack.new_image(
            name=clip.name,
            filepath=str(image_files[0]),
            channel=channel_index,
            frame_start=frame_start,
        )

        # Add images of sequence
        frame = media_reference.start_frame + 1
        for image in image_files[1:]:
            # Get current image number
            match = re.search(
                f"(?<={media_reference.name_prefix})"
                f"(\\d+?)(?={media_reference.name_suffix})",
                image.name,
            )
            if not match:
                print(f"Warning: Could not extract frame number from {image.name}")
                continue

            current_file_number = int(match[0])
            while frame < current_file_number:
                missing_image_name = "".join(
                    [
                        media_reference.name_prefix,
                        str(frame).zfill(media_reference.frame_zero_padding),
                        media_reference.name_suffix,
                    ]
                )
                sequence.elements.append(missing_image_name)

                # Increment current frame
                frame += 1

            # Append the current image
            sequence.elements.append(image.name)

            # Increment current frame
            frame += 1

    # Any other media reference
    else:
        if type(media_reference).__name__ == "UnknownSchema":
            print(f"Error: Unknown schema for {clip}")
            return

        media_path = Path(expandvars(media_reference.target_url))

        # Check for relative path
        if not media_path.is_absolute():
            media_path = ref_dir.joinpath(media_path).resolve()

        # Is it defined to be a sound or actually a sound file
        if kind == "Audio" or media_path.suffix.lower() in extensions["audio"]:
            sequence = sequences_stack.new_sound(
                name=clip.name,
                filepath=str(media_path),
                channel=channel_index,
                frame_start=frame_start,
            )

        # Fallback on guessing if image or movie
        else:
            if media_path.suffix.lower() in extensions["image"]:  # Image
                sequence = sequences_stack.new_image(
                    name=clip.name,
                    filepath=str(media_path),
                    channel=channel_index,
                    frame_start=frame_start,
                )
            elif media_path.suffix.lower() in extensions["video"]:  # Movie
                sequence = sequences_stack.new_movie(
                    name=clip.name,
                    filepath=str(media_path),
                    channel=channel_index,
                    frame_start=frame_start,
                )

    # Apply clip attributes to sequence
    set_attributes(clip, sequence)

    return sequence


def set_attributes(
    element: Union[Stack, Clip],
    sequence: Union[MetaStrip, MovieStrip, SoundStrip],
):
    """Set attributes from element to sequence.

    :param element: OpenTimelineIO element to set attributes from
    :param sequence: Blender sequence to set attributes to
    """
    # Offset
    trimmed_range = element.trimmed_range()
    frame_offset_start = otio.opentime.to_frames(trimmed_range.start_time)
    # Test for optimize, don't modify VSE when not needed
    if sequence.frame_offset_start != frame_offset_start:
        # Keep frame start
        sequence_frame_start = sequence.frame_final_start

        # Set offset
        sequence.frame_offset_start = frame_offset_start

        # Put back frame start in timeline
        sequence.frame_start = sequence_frame_start - frame_offset_start

    # Duration
    duration = otio.opentime.to_frames(trimmed_range.duration)
    # Test for optimize, don't modify VSE when not needed
    if sequence.frame_final_duration != duration:
        sequence.frame_final_duration = duration

    # Data
    name = element.name
    if name:
        sequence.name = name

    # Metadata
    for key, value in element.metadata.items():
        sequence[key] = value
