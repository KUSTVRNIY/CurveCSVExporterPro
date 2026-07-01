import bpy
import csv
import os
import mathutils
from bpy.types import Panel, Operator, PropertyGroup
from bpy.props import StringProperty, BoolProperty

bl_info = {
    "name": "Curve CSV Exporter Pro",
    "author": "rly_ghost",
    "version": (1, 3),
    "location": "View3D > N-Panel > Curve Tools",
    "category": "Export",
    "tracker_url": "https://github.com/KUSTVRNIY/CurveCSVExporterPro/issues"
}

class CURVE_OT_export_csv(Operator):
    bl_idname = "curve.export_csv"
    bl_label = "Export to CSV"
    
    def execute(self, context):
        obj = context.active_object
        if not obj or obj.type != 'CURVE':
            self.report({'ERROR'}, "Выберите объект типа Curve")
            return {'CANCELLED'}
        
        props = context.scene.curve_exporter_props
        
        
        name_to_use = props.custom_filename if props.custom_filename else obj.name
        if not name_to_use.lower().endswith('.csv'):
            name_to_use += ".csv"
            
        file_path = os.path.join(props.export_path, name_to_use)
        
        try:
            with open(file_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Name', 'x', 'y', 'z'])
                
                point_index = 1
                for spline in obj.data.splines:
                    points = spline.bezier_points if spline.type == 'BEZIER' else spline.points
                    for p in points:
                        coord = mathutils.Vector(p.co[:3])
                        if props.use_world:
                            coord = obj.matrix_world @ coord
                        
                        writer.writerow([f"Point_{point_index}", coord[0]*100, coord[1]*100, coord[2]*100])
                        point_index += 1
            
            self.report({'INFO'}, f"Сохранено как: {name_to_use}")
            return {'FINISHED'}
        except Exception as e:
            self.report({'ERROR'}, f"Ошибка: {str(e)}")
            return {'CANCELLED'}

class CurveExporterProperties(PropertyGroup):
    export_path: StringProperty(
        name="Path",
        description="Папка для сохранения",
        default="C:\\",
        subtype='DIR_PATH'
    )
    custom_filename: StringProperty(
        name="File name",
        description="Имя файла",
        default=""
    )
    use_world: BoolProperty(name="World Coordinates", default=True)

class VIEW3D_PT_curve_exporter(Panel):
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Curve Tools'
    bl_label = "CSV Exporter"

    def draw(self, context):
        layout = self.layout
        props = context.scene.curve_exporter_props
        obj = context.active_object
        
        layout.prop(props, "export_path")
        
        if obj and obj.type == 'CURVE':
            layout.label(text=f"Curve: {obj.name}", icon='CURVE_DATA')
            row = layout.row()
            row.prop(props, "custom_filename", text="File name")
            final_name = props.custom_filename if props.custom_filename else obj.name
            if not final_name.lower().endswith('.csv'): final_name += ".csv"
            layout.label(text=f"Result: {final_name}", icon='FILE_TEXT')
        else:
            layout.label(text="Выберите кривую!", icon='INFO')
            
        layout.separator()
        layout.prop(props, "use_world")
        layout.operator("curve.export_csv", text="Export Selected Curve")

classes = (CurveExporterProperties, CURVE_OT_export_csv, VIEW3D_PT_curve_exporter)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.curve_exporter_props = bpy.props.PointerProperty(type=CurveExporterProperties)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    del bpy.types.Scene.curve_exporter_props

if __name__ == "__main__":
    register()