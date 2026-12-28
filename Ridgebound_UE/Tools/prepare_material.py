"""Executed by UE 5.8 PythonScriptPlugin via Tools/Unreal.ps1, never by the game."""
from pathlib import Path
import unreal

FOLDER = "/Game/Ridgebound"
NAME = "M_Trail"
PACKAGE = f"{FOLDER}/{NAME}"
LIT = unreal.MaterialShadingModel.MSM_DEFAULT_LIT


def ensure_trail_material():
    """Generate an opaque vertex-painted surface once. Preserve subsequent artist edits."""
    assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
    content = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()))
    disk_file = content / "Ridgebound" / f"{NAME}.uasset"
    if disk_file.exists() or assets.does_asset_exist(PACKAGE):
        current = assets.load_asset(PACKAGE)
        if not isinstance(current, unreal.Material):
            raise RuntimeError(f"Cannot load a Material from occupied package {PACKAGE}")
        if not current.get_editor_property("two_sided") or current.get_editor_property("shading_model") != LIT:
            raise RuntimeError(f"Existing {PACKAGE} must be two-sided and Default Lit. Preserved unchanged.")
        unreal.log(f"Ridgebound: keeping existing {PACKAGE} without modifying its graph")
        return

    factory = unreal.MaterialFactoryNew()
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    material = tools.create_asset(NAME, FOLDER, unreal.Material, factory)
    if not material:
        raise RuntimeError(f"Could not create {PACKAGE}")
    material.set_editor_property("two_sided", True)
    material.set_editor_property("shading_model", LIT)
    graph = unreal.MaterialEditingLibrary
    vertex = graph.create_material_expression(material, unreal.MaterialExpressionVertexColor, -360, 0)
    if not vertex or not graph.connect_material_property(vertex, "", unreal.MaterialProperty.MP_BASE_COLOR):
        raise RuntimeError("Could not connect vertex RGB to Base Color")
    graph.recompile_material(material)
    if not assets.save_loaded_asset(material, False) or not disk_file.is_file():
        raise RuntimeError(f"Could not persist {PACKAGE}")
    unreal.log(f"Ridgebound: saved {PACKAGE} with vertex RGB wired to Base Color")


ensure_trail_material()
# Kept in a separate file so the surface import can be tested independently.
import runpy
runpy.run_path(str(Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))/'Tools'/'surfaces.py'))

runpy.run_path(str(Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))/'Tools'/'s5_materials.py'))
runpy.run_path(str(Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))/'Tools'/'ue_tires.py'))

runpy.run_path(str(Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))/'Tools'/'ue_blackpine_ford.py'))
runpy.run_path(str(Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))/'Tools'/'ue_contacts.py'))
