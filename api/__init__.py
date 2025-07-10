from typing import List, Tuple, Union, Optional
import opentimelineio as otio
import bpy
import asyncio
import re
from pathlib import Path
from os.path import expandvars
from bpy.types import MetaSequence, MovieSequence, SoundSequence

from opentimelineio.schema import (
    Clip,
    ExternalReference,
    Gap,
    ImageSequenceReference,
    Stack,
    Timeline,
    Track,
)
from opentimelineio.opentime import RationalTime, TimeRange


from .timeline import build_timeline, build_clip, set_attributes, build_composable


__all__ = [
    "build_timeline",
    "build_clip",
    "set_attributes",
    "build_composable",
]


def get_available_adapters_items(read=False, write=False) -> List[Tuple[str, str, str]]:
    """Build available adapters as enum items.

    :param read: Only read formats
    :param write: Only write formats
    :return: List of items as `[(id, name, description), ...]`
    """
    # Get OTIO adaters
    defined_adapters = otio.adapters.suffixes_with_defined_adapters(
        read=read, write=write
    )

    # Build items
    active_plugin_manifest = otio.plugins.ActiveManifest()
    adapters_plugins = getattr(active_plugin_manifest, "adapters")
    items = []
    for plug in adapters_plugins:
        info = plug.plugin_info_map()

        for suffix in plug.suffixes:  # One item by suffix
            if suffix in defined_adapters:
                items.append((f".{suffix}", f"{info['name']} (.{suffix})", info["doc"]))

    return items
