# ##### BEGIN GPL LICENSE BLOCK #####
#
#  This program is free software; you can redistribute it and/or
#  modify it under the terms of the GNU General Public License
#  as published by the Free Software Foundation; either version 2
#  of the License, or (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with this program; if not, write to the Free Software Foundation,
#  Inc., 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301, USA.
#
# ##### END GPL LICENSE BLOCK #####

# <pep8-80 compliant>

"""Exports.
"""

import os

import bpy


def _export_frames(context, operator, label, file_path, frame_start,
                   frame_end, write_model):

    import rtcw_et_model_tools.blender.core.collection as collection_m
    import rtcw_et_model_tools.common.timer as timer_m
    import rtcw_et_model_tools.common.reporter as reporter_m

    reporter_m.reset_state()

    try:
        if frame_start > frame_end:
            raise ValueError("Start frame must not be greater than end frame")

        timer = timer_m.Timer()
        reporter_m.info("{} export started: frames {}..{}"
                        .format(label, frame_start, frame_end))

        mdi_model, _ = collection_m.read(frame_start=frame_start,
                                         frame_end=frame_end)
        write_model(mdi_model, file_path)

        time = timer.time()
        reporter_m.info("{} export DONE (time={})".format(label, time))

        num_warnings = len(reporter_m.get_warnings())
        reporter_m.info("Number of warnings: {}".format(num_warnings))
        operator.report({'INFO'}, "{} export DONE (frames {}..{})"
                        .format(label, frame_start, frame_end))

    except Exception as error:
        reporter_m.exception(error)
        operator.report({'ERROR'}, error.__str__())
        return {'CANCELLED'}

    return {'FINISHED'}


class REMT_PT_Export(bpy.types.Panel):
    """Panel for export operations.
    """

    bl_label = "Export"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_context = "objectmode"
    bl_category = "RtCW/ET"

    def draw(self, context):

        layout = self.layout

        row = layout.row()
        row.prop(context.scene, "remt_export_format")

        if context.scene.remt_export_format == "MD3":

            row = layout.row()
            row.prop(context.scene,
                    "remt_md3_export_path")

            row = layout.row()
            row.operator("remt.md3_export_current_frame",
                         text="Export Current Frame",
                         icon="EXPORT")

            row = layout.row()
            row.operator("remt.md3_exporter",
                         text="Export Custom Range...",
                         icon="EXPORT")

        elif context.scene.remt_export_format == "MDC":

            row = layout.row()
            row.prop(context.scene,
                    "remt_mdc_export_path")

            row = layout.row()
            row.operator("remt.mdc_export_current_frame",
                         text="Export Current Frame",
                         icon="EXPORT")

            row = layout.row()
            row.operator("remt.mdc_exporter",
                         text="Export Custom Range...",
                         icon="EXPORT")

        elif context.scene.remt_export_format == "MDS":

            row = layout.row()
            row.prop(context.scene,
                    "remt_mds_export_path")

            row = layout.row()
            row.prop(context.scene,
                    "remt_mds_collapse_frame_export")

            row = layout.row()
            row.operator("remt.mds_exporter",
                            text="Export",
                            icon="EXPORT")

        elif context.scene.remt_export_format == "MDM/MDX":

            row = layout.row()
            row.prop(context.scene,
                    "remt_mdm_export_path")

            row = layout.row()
            row.prop(context.scene,
                    "remt_mdx_export_path")

            row = layout.row()
            row.prop(context.scene,
                    "remt_mdmmdx_collapse_frame_export")

            row = layout.row()
            row.operator("remt.mdmmdx_exporter",
                            text="Export",
                            icon="EXPORT")

        elif context.scene.remt_export_format == "TAG":

            row = layout.row()
            row.prop(context.scene,
                    "remt_tag_export_path")

            row = layout.row()
            row.operator("remt.tag_exporter",
                            text="Export",
                            icon="EXPORT")

        else:

            pass


class REMT_OT_MD3ExportCurrentFrame(bpy.types.Operator):
    """Export the current MD3 state as one static frame."""

    bl_idname = "remt.md3_export_current_frame"
    bl_label = "Export MD3 Current Frame"
    bl_description = "Export the current evaluated state as a one-frame MD3"

    def execute(self, context):

        import rtcw_et_model_tools.md3.facade as md3_facade_m

        file_path = bpy.path.abspath(context.scene.remt_md3_export_path)
        frame = context.scene.frame_current
        return _export_frames(context, self, "MD3", file_path,
                              frame, frame, md3_facade_m.write)


class REMT_OT_MD3Export(bpy.types.Operator):
    """Operator for exporting a custom MD3 frame range."""

    bl_idname = "remt.md3_exporter"
    bl_label = "Export MD3 Custom Range"
    bl_description = "Export an inclusive custom frame range to MD3"

    range_start: bpy.props.IntProperty(
        name="Start Frame", description="First frame to export", default=1,
        options={'SKIP_SAVE'})
    range_end: bpy.props.IntProperty(
        name="End Frame", description="Last frame to export", default=1,
        options={'SKIP_SAVE'})

    def invoke(self, context, event):

        self.range_start = context.scene.frame_start
        self.range_end = context.scene.frame_end
        return context.window_manager.invoke_props_dialog(
            self, title="Export MD3 Custom Range", confirm_text="Export")

    def draw(self, context):

        layout = self.layout
        layout.prop(self, "range_start")
        layout.prop(self, "range_end")

    def execute(self, context):

        import rtcw_et_model_tools.md3.facade as md3_facade_m

        scene = context.scene
        if self.properties.is_property_set("range_start"):
            frame_start = self.range_start
        else:
            frame_start = scene.frame_start
        if self.properties.is_property_set("range_end"):
            frame_end = self.range_end
        else:
            frame_end = scene.frame_end

        file_path = bpy.path.abspath(scene.remt_md3_export_path)
        return _export_frames(context, self, "MD3", file_path,
                              frame_start, frame_end, md3_facade_m.write)


class REMT_OT_MDCExportCurrentFrame(bpy.types.Operator):
    """Export the current MDC state as one static frame."""

    bl_idname = "remt.mdc_export_current_frame"
    bl_label = "Export MDC Current Frame"
    bl_description = "Export the current evaluated state as a one-frame MDC"

    def execute(self, context):

        import rtcw_et_model_tools.mdc.facade as mdc_facade_m

        file_path = bpy.path.abspath(context.scene.remt_mdc_export_path)
        frame = context.scene.frame_current
        return _export_frames(context, self, "MDC", file_path,
                              frame, frame, mdc_facade_m.write)


class REMT_OT_MDCExport(bpy.types.Operator):
    """Operator for exporting a custom MDC frame range."""

    bl_idname = "remt.mdc_exporter"
    bl_label = "Export MDC Custom Range"
    bl_description = "Export an inclusive custom frame range to MDC"

    range_start: bpy.props.IntProperty(
        name="Start Frame", description="First frame to export", default=1,
        options={'SKIP_SAVE'})
    range_end: bpy.props.IntProperty(
        name="End Frame", description="Last frame to export", default=1,
        options={'SKIP_SAVE'})

    def invoke(self, context, event):

        self.range_start = context.scene.frame_start
        self.range_end = context.scene.frame_end
        return context.window_manager.invoke_props_dialog(
            self, title="Export MDC Custom Range", confirm_text="Export")

    def draw(self, context):

        layout = self.layout
        layout.prop(self, "range_start")
        layout.prop(self, "range_end")

    def execute(self, context):

        import rtcw_et_model_tools.mdc.facade as mdc_facade_m

        scene = context.scene
        if self.properties.is_property_set("range_start"):
            frame_start = self.range_start
        else:
            frame_start = scene.frame_start
        if self.properties.is_property_set("range_end"):
            frame_end = self.range_end
        else:
            frame_end = scene.frame_end

        file_path = bpy.path.abspath(scene.remt_mdc_export_path)
        return _export_frames(context, self, "MDC", file_path,
                              frame_start, frame_end, mdc_facade_m.write)


class REMT_OT_MDSExport(bpy.types.Operator):
    """Operator for exporting to MDS file format.
    """

    bl_idname = "remt.mds_exporter"
    bl_label = "Export to MDS file format"
    bl_description = "Export to MDS file format"

    @staticmethod
    def _parse_input(context):

        mds_file_path = context.scene.remt_mds_export_path
        mds_file_path = bpy.path.abspath(mds_file_path)

        collapse_frame = context.scene.remt_mds_collapse_frame_export

        return (mds_file_path, collapse_frame)

    def execute(self, context):
        """Export MDS file format.
        """

        import rtcw_et_model_tools.mds.facade as mds_facade_m
        import rtcw_et_model_tools.mdi.mdi as mdi_m
        import rtcw_et_model_tools.blender.core.collection as collection_m
        import rtcw_et_model_tools.common.timer as timer_m
        import rtcw_et_model_tools.common.reporter as reporter_m

        reporter_m.reset_state()

        try:

            mds_file_path, collapse_frame = self._parse_input(context)

            timer = timer_m.Timer()
            reporter_m.info("MDS export started ...")

            mdi_model, collapse_frame = collection_m.read(collapse_frame)
            mds_facade_m.write(mdi_model, mds_file_path, collapse_frame)

            time = timer.time()
            reporter_m.info("MDS export DONE (time={})".format(time))

            num_warnings = len(reporter_m.get_warnings())
            reporter_m.info("Number of warnings: {}".format(num_warnings))

            self.report({'INFO'}, "MDS export DONE")

        except Exception as error:

            reporter_m.exception(error)
            self.report({'ERROR'}, error.__str__())
            return {'CANCELLED'}

        return {'FINISHED'}


class REMT_OT_MDMMDXExport(bpy.types.Operator):
    """Operator for exporting to MDM/MDX file format.
    """

    bl_idname = "remt.mdmmdx_exporter"
    bl_label = "Export to MDM/MDX file format"
    bl_description = "Export to MDM/MDX file format"

    @staticmethod
    def _parse_input(context):

        mdm_file_path = context.scene.remt_mdm_export_path
        if mdm_file_path:
            mdm_file_path = bpy.path.abspath(mdm_file_path)
        else:
            mdm_file_path = None

        mdx_file_path = context.scene.remt_mdx_export_path
        if mdx_file_path:
            mdx_file_path = bpy.path.abspath(mdx_file_path)
        else:
            mdx_file_path = None

        if not (mdm_file_path or mdx_file_path):
            raise Exception("Must provide at least 1 export path.")

        collapse_frame = context.scene.remt_mdmmdx_collapse_frame_export

        return (mdm_file_path, mdx_file_path, collapse_frame)

    def execute(self, context):
        """Export MDM/MDX file format.
        """

        import rtcw_et_model_tools.mdmmdx.facade as mdmmdx_facade_m
        import rtcw_et_model_tools.mdi.mdi as mdi_m
        import rtcw_et_model_tools.blender.core.collection as collection_m
        import rtcw_et_model_tools.common.timer as timer_m
        import rtcw_et_model_tools.common.reporter as reporter_m

        reporter_m.reset_state()

        try:

            mdm_file_path, mdx_file_path, collapse_frame = \
                self._parse_input(context)

            timer = timer_m.Timer()
            reporter_m.info("MDM/MDX export started ...")

            mdi_model, collapse_frame = collection_m.read(collapse_frame)
            mdmmdx_facade_m.write(mdi_model, mdm_file_path, mdx_file_path,
                                  collapse_frame)

            time = timer.time()
            reporter_m.info("MDM/MDX  export DONE (time={})".format(time))

            num_warnings = len(reporter_m.get_warnings())
            reporter_m.info("Number of warnings: {}".format(num_warnings))

            self.report({'INFO'}, "MDM/MDX export DONE")

        except Exception as error:

            reporter_m.exception(error)
            self.report({'ERROR'}, error.__str__())
            return {'CANCELLED'}

        return {'FINISHED'}


class REMT_OT_TAGExport(bpy.types.Operator):
    """Operator for exporting to TAG file format.
    """

    bl_idname = "remt.tag_exporter"
    bl_label = "Export to TAG file format"
    bl_description = "Export to TAG file format"

    @staticmethod
    def _parse_input(context):

        tag_file_path = context.scene.remt_tag_export_path
        tag_file_path = bpy.path.abspath(tag_file_path)

        return tag_file_path

    def execute(self, context):
        """Export to TAG file format.
        """

        import rtcw_et_model_tools.tag.facade as tag_facade_m
        import rtcw_et_model_tools.mdi.mdi as mdi_m
        import rtcw_et_model_tools.blender.core.collection as collection_m
        import rtcw_et_model_tools.common.timer as timer_m
        import rtcw_et_model_tools.common.reporter as reporter_m

        reporter_m.reset_state()

        try:

            tag_file_path = self._parse_input(context)

            timer = timer_m.Timer()
            reporter_m.info("TAG export started ...")

            mdi_model, _ = collection_m.read()
            tag_facade_m.write(mdi_model, tag_file_path)

            time = timer.time()
            reporter_m.info("TAG export DONE (time={})".format(time))

            num_warnings = len(reporter_m.get_warnings())
            reporter_m.info("Number of warnings: {}".format(num_warnings))

            self.report({'INFO'}, "TAG export DONE")

        except Exception as error:

            reporter_m.exception(error)
            self.report({'ERROR'}, error.__str__())
            return {'CANCELLED'}

        return {'FINISHED'}


# Registration
# ==============================

classes = (
    REMT_PT_Export,
    REMT_OT_MD3ExportCurrentFrame,
    REMT_OT_MD3Export,
    REMT_OT_MDCExportCurrentFrame,
    REMT_OT_MDCExport,
    REMT_OT_MDSExport,
    REMT_OT_MDMMDXExport,
    REMT_OT_TAGExport,
)

def register():

    for cls in classes:
        bpy.utils.register_class(cls)

    bpy.types.Scene.remt_export_format = \
        bpy.props.EnumProperty(
            name = "Format",
            description = "Choose which format to export",
            items = [("MD3", "MD3", ""),
                     ("MDC", "MDC", ""),
                     ("MDS", "MDS", ""),
                     ("MDM/MDX", "MDM/MDX", ""),
                     ("TAG", "TAG", "")],
            default = "MD3")

    bpy.types.Scene.remt_md3_export_path = \
        bpy.props.StringProperty(
            name="MD3 Filepath",
            description="Path to MD3 file",
            subtype='FILE_PATH')

    bpy.types.Scene.remt_mdc_export_path = \
        bpy.props.StringProperty(
            name="MDC Filepath",
            description="Path to MDC file",
            subtype='FILE_PATH')

    bpy.types.Scene.remt_mds_export_path = \
        bpy.props.StringProperty(
            name="MDS Filepath",
            description="Path to MDS file",
            subtype='FILE_PATH')

    bpy.types.Scene.remt_mdm_export_path = \
        bpy.props.StringProperty(
            name="MDM Filepath",
            description="Path to MDM file",
            subtype='FILE_PATH')

    bpy.types.Scene.remt_mdx_export_path = \
        bpy.props.StringProperty(
            name="MDX Filepath",
            description="Path to MDX file",
            subtype='FILE_PATH')

    bpy.types.Scene.remt_tag_export_path = \
        bpy.props.StringProperty(
            name="TAG Filepath",
            description="Path to TAG file",
            subtype='FILE_PATH')

    bpy.types.Scene.remt_mds_collapse_frame_export = \
        bpy.props.IntProperty(
            name = "Collapse Frame",
            description = "Collapse frame for LOD data",
            default = 0,
            min = 0,
            max = 1000000
            )

    bpy.types.Scene.remt_mdmmdx_collapse_frame_export = \
        bpy.props.IntProperty(
            name = "Collapse Frame",
            description = "Collapse frame for LOD data",
            default = 0,
            min = 0,
            max = 1000000
            )

def unregister():

    for cls in classes:
        bpy.utils.unregister_class(cls)

    del bpy.types.Scene.remt_export_format
    del bpy.types.Scene.remt_md3_export_path
    del bpy.types.Scene.remt_mdc_export_path
    del bpy.types.Scene.remt_mds_export_path
    del bpy.types.Scene.remt_mdm_export_path
    del bpy.types.Scene.remt_mdx_export_path
    bpy.types.Scene.remt_tag_export_path
    del bpy.types.Scene.remt_mds_collapse_frame_export
    del bpy.types.Scene.remt_mdmmdx_collapse_frame_export
