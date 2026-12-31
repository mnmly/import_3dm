#!python3
import os

import pytest

import bpy
import addon_utils


testfiles = [
    "units/boxes_in_cm.3dm",
    "units/boxes_in_ft.3dm",
    "units/boxes_in_in.3dm",
]

# ############################################################################## #
# autouse fixtures
# ############################################################################## #


@pytest.fixture(scope="session", autouse=True)
def enable_addon():
    addon_utils.enable("import_3dm")


# ############################################################################## #
# test cases
# ############################################################################## #

@pytest.mark.parametrize("filepath", testfiles)
def test_create_article(filepath):
    bpy.ops.import_3dm.some_data(filepath=filepath)


def test_each_file_gets_its_own_layers_collection():
    from import_3dm.converters.utils import get_or_create_child_collection

    file_a = bpy.data.collections.new("file_a")
    file_b = bpy.data.collections.new("file_b")

    layers_a = get_or_create_child_collection(bpy.context, file_a, "Layers")
    layers_b = get_or_create_child_collection(bpy.context, file_b, "Layers")

    assert layers_a != layers_b
    assert file_a.children[:] == [layers_a]
    assert file_b.children[:] == [layers_b]

    # importing the same file again reuses its collection
    assert get_or_create_child_collection(bpy.context, file_a, "Layers") == layers_a
    assert get_or_create_child_collection(bpy.context, file_b, "Layers") == layers_b


def test_import_multiple_files():
    directory = os.path.abspath("units")
    names = ["boxes_in_cm", "boxes_in_ft"]
    for name in names:
        if name in bpy.data.collections:
            bpy.data.collections.remove(bpy.data.collections[name])

    result = bpy.ops.import_3dm.some_data(
        directory=directory,
        files=[{"name": name + ".3dm"} for name in names],
    )

    assert result == {'FINISHED'}
    for name in names:
        assert name in bpy.context.scene.collection.children


def test_unreadable_file_does_not_stop_the_others():
    if "boxes_in_in" in bpy.data.collections:
        bpy.data.collections.remove(bpy.data.collections["boxes_in_in"])

    result = bpy.ops.import_3dm.some_data(
        directory=os.path.abspath("units"),
        files=[{"name": "missing.3dm"}, {"name": "boxes_in_in.3dm"}],
    )

    assert result == {'FINISHED'}
    assert "boxes_in_in" in bpy.context.scene.collection.children
