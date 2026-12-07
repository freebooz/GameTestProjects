"""Render the actual level sequence in an offscreen Play-in-Editor world."""
import json
from pathlib import Path
import unreal as u

work = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())) / "DragonTakes"
request = json.loads((work / "render_request.json").read_text(encoding="utf-8-sig"))
dest = work / request["name"]
dest.mkdir(exist_ok=True)
state = dest / "job.json"
queue = u.MoviePipelineQueue()
job = queue.allocate_new_job(u.MoviePipelineExecutorJob)
base = "/Game/ArcaneMissiles/Dragon/Demo/"
job.job_name = "AstralDrakes"
job.map = u.SoftObjectPath(base + "L_AstralDrakes.L_AstralDrakes")
job.sequence = u.SoftObjectPath(base + "LS_AstralDrakes.LS_AstralDrakes")
config = job.get_configuration()
settings = config.find_or_add_setting_by_class(u.MoviePipelineOutputSetting)
settings.set_editor_property("output_directory", u.DirectoryPath(str(dest)))
settings.set_editor_property("file_name_format", "{frame_number}")
settings.set_editor_property("zero_pad_frame_numbers", 4)
settings.set_editor_property("output_resolution", u.IntPoint(request.get("width",1600),request.get("height",900)))
settings.set_editor_property("use_custom_playback_range", True)
settings.set_editor_property("custom_start_frame", request["start"])
settings.set_editor_property("custom_end_frame", request["end"])
settings.set_editor_property("override_existing_output", True)
settings.set_editor_property('use_custom_frame_rate', True)
settings.set_editor_property('output_frame_rate', u.FrameRate(60,1))
config.find_or_add_setting_by_class(u.MoviePipelineDeferredPassBase)
config.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_PNG)
aa = config.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting)
aa.set_editor_property("override_anti_aliasing", True)
aa.set_editor_property("anti_aliasing_method", u.AntiAliasingMethod.AAM_NONE)
aa.set_editor_property("spatial_sample_count", 4)
aa.set_editor_property("temporal_sample_count", 1)
aa.set_editor_property("engine_warm_up_count", 4)
aa.set_editor_property("render_warm_up_count", 0)
console = config.find_or_add_setting_by_class(u.MoviePipelineConsoleVariableSetting)
for key, value in {"r.ScreenPercentage":100, "r.Tonemapper.Sharpen":0, "r.MotionBlurQuality":0}.items():
    console.add_or_update_console_variable(key,value)
executor = u.MoviePipelinePIEExecutor()


def finished(_executor, success):
    state.write_text(json.dumps({"finished":True, "success":bool(success)}),encoding="utf-8")


executor.on_executor_finished_delegate.add_callable_unique(finished)
# The asynchronous Unreal executor and Python delegates must outlive this command.
import builtins
builtins.arcane_render_job = (executor,queue,finished)
state.write_text(json.dumps({"finished":False}), encoding="utf-8")
executor.execute(queue)
print("Rendering", request, "to", str(dest))
