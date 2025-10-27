from typing import Union

from bpy.app import version

from bpy.types import SequenceEditor

if version < (4, 4, 0):
    from bpy.types import MetaSequence as MetaStrip
else:
    from bpy.types import MetaStrip

def get_strips(stack: Union[SequenceEditor, MetaStrip]):
    """Getting attribute `strips` or `sequences` depending on Blender version"""
    if version < (4, 4, 0):
        return stack.sequences
    else:
        return stack.strips

def get_strips_all(stack: Union[SequenceEditor, MetaStrip]):
    """Getting attribute `strips_all` or `sequences_all` depending on Blender version"""
    if version < (4, 4, 0):
        return stack.sequences_all
    else:
        return stack.strips_all
