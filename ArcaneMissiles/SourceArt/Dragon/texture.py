from pathlib import Path
import unreal as u
folder=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'SourceArt'
if (folder/'Dragon').exists():folder=folder/'Dragon'
exec((folder/'material_base.py').read_text(encoding='utf-8-sig'))
asset=art+'/T_WyrmCrown'
if not assets.does_asset_exist(asset):
    task=u.AssetImportTask()
    for k,v in dict(filename=str(folder/'T_WyrmCrown.png'),destination_path=art,automated=True,replace_existing=False,save=True).items(): task.set_editor_property(k,v)
    tools.import_asset_tasks([task])
tex=assets.load_asset(asset)
assert tex
tex.set_editor_property('address_x',u.TextureAddress.TA_CLAMP)
tex.set_editor_property('address_y',u.TextureAddress.TA_CLAMP)
tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_BC7)
tex.set_editor_property('power_of_two_mode',u.TexturePowerOfTwoSetting.STRETCH_TO_POWER_OF_TWO)
tex.set_editor_property('srgb',True)
assert assets.save_loaded_asset(tex,False)
print(tex.get_path_name(),tex.blueprint_get_size_x(),tex.blueprint_get_size_y())
