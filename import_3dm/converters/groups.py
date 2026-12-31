# MIT License

# Copyright (c) 2018-2024 Nathan Letwory, Joel Putnam, Tom Svilans, Lukas Fertig

# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:

# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.

# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
from . import utils

def handle_groups(context,attr,toplayer, import_nested_groups):
    #check if object is member of one or more groups
    if attr.GroupCount>0:
        group_list = attr.GetGroupList()
        group_prefix = "Group_"
        group_col_id = "Groups"

        #main collection to hold all groups of this file
        gcol = utils.get_or_create_child_collection(context, toplayer, group_col_id)

        #loop through the group ids that the object belongs to, build a hierarchy and link the object to the lowest one
        #start at the outermost group, so that a parent is always in place before its children
        pcol = gcol
        for index, gid in reversed(list(enumerate(group_list))):
            #group ids are only unique within a file, so only look for existing groups below this file's main collection
            child_id = group_prefix + str(gid)
            ccol = utils.find_collection(gcol.children_recursive, child_id)
            if ccol is None:
                ccol = context.blend_data.collections.new(name=child_id)

            #if child group is not yet linked to its parent, do so
            if not ccol.name in pcol.children:
                pcol.children.link(ccol)

            #with nesting the next group goes into this one, otherwise all go into the main group collection
            if import_nested_groups:
                pcol = ccol

            #get the last create blender object by its id
            last_obj=None
            for o in context.blend_data.objects:
                if o.get('rhid', None) == str(attr.Id):
                    last_obj=o

            if last_obj:
                #if were in the lowest group of the hierarchy and nesting is enabled, link the object to the collection
                if index==0 and import_nested_groups:
                    try:
                        ccol.objects.link(last_obj)
                    except Exception:
                        pass
                #if nested import is disabled, link to every collection it belongs to
                elif not import_nested_groups:
                    try:
                        ccol.objects.link(last_obj)
                    except Exception:
                        pass
