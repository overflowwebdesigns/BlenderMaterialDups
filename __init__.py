"""
Blender Material Duplicates Consolidation Addon
Consolidates duplicate materials (e.g., Material.001, Material.002) back to their base material
"""

bl_info = {
    "name": "Material Duplicates Consolidator",
    "author": "Your Name",
    "version": (1, 0, 0),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar > Materials",
    "description": "Consolidate duplicate materials (.001, .002, etc.) to base materials in a collection",
    "category": "Material",
}

import bpy
import re
from bpy.types import Operator, Panel, PropertyGroup
from bpy.props import PointerProperty


class MATERIAL_OT_consolidate_duplicates(Operator):
    """Consolidate duplicate materials in selected collection"""
    bl_idname = "material.consolidate_duplicates"
    bl_label = "Consolidate Material Duplicates"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        scene = context.scene
        mat_props = scene.material_consolidator

        # Get the selected collection
        collection = mat_props.target_collection

        if not collection:
            self.report({'ERROR'}, "Please select a collection first")
            return {'CANCELLED'}

        # Statistics
        materials_consolidated = 0
        objects_processed = 0

        # Pattern to match material names with .### suffix
        duplicate_pattern = re.compile(r'^(.+)\.(\d{3})$')

        # Iterate through all objects in the collection
        for obj in collection.all_objects:
            # Only process objects that can have materials
            if not hasattr(obj, 'material_slots'):
                continue

            objects_processed += 1

            # Check each material slot
            for slot_idx, slot in enumerate(obj.material_slots):
                if not slot.material:
                    continue

                material = slot.material
                mat_name = material.name

                # Check if this is a duplicate material
                match = duplicate_pattern.match(mat_name)
                if match:
                    base_name = match.group(1)

                    # Look for the base material
                    base_material = bpy.data.materials.get(base_name)

                    if base_material:
                        # Replace with base material
                        slot.material = base_material
                        materials_consolidated += 1
                        print(f"Replaced '{mat_name}' with '{base_name}' on object '{obj.name}'")
                    else:
                        # Base material doesn't exist, rename this one to be the base
                        material.name = base_name
                        materials_consolidated += 1
                        print(f"Renamed '{mat_name}' to '{base_name}' (no base material found)")

        # Report results
        if materials_consolidated > 0:
            self.report({'INFO'},
                f"Consolidated {materials_consolidated} material(s) across {objects_processed} object(s)")
        else:
            self.report({'INFO'},
                f"No duplicate materials found in {objects_processed} object(s)")

        return {'FINISHED'}


class MaterialConsolidatorProperties(PropertyGroup):
    """Properties for the Material Consolidator addon"""
    target_collection: PointerProperty(
        name="Collection",
        type=bpy.types.Collection,
        description="Collection to process for duplicate materials"
    )


class VIEW3D_PT_material_consolidator(Panel):
    """Panel for Material Consolidator in 3D View sidebar"""
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Materials"
    bl_label = "Material Consolidator"

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        mat_props = scene.material_consolidator

        # Collection selector
        layout.label(text="Select Collection:")
        layout.prop(mat_props, "target_collection", text="")

        # Consolidate button
        layout.separator()
        row = layout.row()
        row.scale_y = 1.5
        row.operator("material.consolidate_duplicates", icon='MATERIAL')

        # Info box
        layout.separator()
        box = layout.box()
        box.label(text="This will consolidate materials like:")
        box.label(text="  Glass.004 → Glass", icon='FORWARD')
        box.label(text="  Door/Shutter.001 → Door/Shutter", icon='FORWARD')


# Registration
classes = (
    MaterialConsolidatorProperties,
    MATERIAL_OT_consolidate_duplicates,
    VIEW3D_PT_material_consolidator,
)


def register():
    """Register addon classes and properties"""
    for cls in classes:
        bpy.utils.register_class(cls)

    bpy.types.Scene.material_consolidator = PointerProperty(type=MaterialConsolidatorProperties)


def unregister():
    """Unregister addon classes and properties"""
    del bpy.types.Scene.material_consolidator

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
