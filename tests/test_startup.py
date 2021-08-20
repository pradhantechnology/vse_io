import pytest
from addon_helper import get_version
import importlib
from pathlib import Path

import bpy

import opentimelineio as otio


def test_opentimelineio_import():
    """OpenTimelineIO module import"""

    assert importlib.import_module("opentimelineio")


def test_load_timeline():
    """Timeline loading"""

    source_timeline_path = Path(__file__).parent.joinpath("data", "timeline_test.otio")
    source_timeline = otio.adapters.read_from_file(str(source_timeline_path))

    # Load timeline
    bpy.ops.sequencer.import_editing(filepath=source_timeline_path.as_posix())

    scene = bpy.context.scene
    sequence_editor = scene.sequence_editor

    # Tracks in sequencer matches the tracks in the source timeline
    assert len(source_timeline.tracks) == len(scene.tracks)
    assert {t.name for t in source_timeline.tracks} == {t.name for t in scene.tracks}
