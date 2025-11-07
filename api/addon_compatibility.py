from typing import Union

from bpy.app import version

from bpy.types import SequenceEditor

if version < (4, 4, 0):
    from bpy.types import MetaSequence as MetaStrip
else:
    from bpy.types import MetaStrip

def get_strips(stack: Union[SequenceEditor, MetaStrip]):
    """Getting attribute `strips` or `sequences` depending on Blender version.
    
    Used to support Blender's API for versions <4.4, when 4.2 will no longer
    be LTS this function will be removed.

    :param stack: Stack to get strips from
    """
    if version < (4, 4, 0):
        return stack.sequences
    else:
        return stack.strips
