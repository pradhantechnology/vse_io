from typing import Union

import warnings

from bpy.app import version

from bpy.types import SequenceEditor

if version < (4, 4, 0):
    from bpy.types import MetaSequence as MetaStrip
else:
    from bpy.types import MetaStrip

warnings.filterwarnings("once", category=DeprecationWarning)

def get_strips(stack: Union[SequenceEditor, MetaStrip]):
    """Getting attribute `strips` or `sequences` depending on Blender version.
    
    Used to support Blender's API for versions <4.4, when 4.2 will no longer
    be LTS this function will be removed.

    :param stack: Stack to get strips from
    """

    warnings.warn(
        "\n"
        "INFO : OpenTimelineIO Addon :\n"
        "Function get_strips() is temporary and only exists to ensure compatibility for Blender versions inferior to 4.4.\n"
        "When 4.2 will no longer be in LTS, this function will be removed.",
        DeprecationWarning,
    )

    if version < (4, 4, 0):
        return stack.sequences
    else:
        return stack.strips
