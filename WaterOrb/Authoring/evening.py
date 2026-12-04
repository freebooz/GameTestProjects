"""The moonlit pool is a standalone showcase. The grid study remains in L_WaterOrb."""
import unreal as u
R='/Game/WaterOrb/'
B=R+'Demo/'
V=u.Vector
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
ed=u.get_editor_subsystem(u.EditorActorSubsystem)
engine=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib=u.EditorAssetLibrary
lib.make_directory(B)
path=B+'L_BlueHour'
if not engine.get_editor_world().get_path_name().startswith(path+'.'):
    if lib.does_asset_exist(path):assert level.load_level(path)
    else:assert level.new_level(path)
assert engine.get_editor_world().get_path_name().startswith(path+'.')
def put(cls,label,p,r=u.Rotator()):
    a=next((x for x in ed.get_all_level_actors() if x.get_actor_label()==label),None)
    if a is None:a=ed.spawn_actor_from_class(cls,p,r,False)
    a.set_actor_label(label);a.set_actor_location_and_rotation(p,r,False,False)
    return a
for label,loc,rot,size,sm,mat in [
    ('Mirror lake',V(0,0,-5),u.Rotator(),V(28,28,.1),'/Engine/BasicShapes/Cube','Lake'),
    ('Far haze',V(913,0,417),u.Rotator(0,90,0),V(9,22,.1),'/Engine/BasicShapes/Cube','BlueHour'),
    ('Alder grove',V(),u.Rotator(),V(1,1,1),B+'SM_NightGrove','Grove'),
    ('Basalt',V(),u.Rotator(),V(1,1,1),B+'SM_Banks','Shale'),
    ('Shafts',V(224,0,185),u.Rotator(0,90,0),V(5,8,1),'/Engine/BasicShapes/Plane','Shafts'),
    ('Fireflies',V(),u.Rotator(),V(1,1,1),B+'SM_Glowworms','Glowworms'),
    ('Sedges',V(),u.Rotator(),V(1,1,1),B+'SM_Sedges','Frond')]:
    a=put(u.StaticMeshActor,label,loc,rot)
    c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE)
    asset=lib.load_asset(sm);assert asset
    c.set_static_mesh(asset)
    surface=lib.load_asset(R+'Art/M_'+mat);assert surface
    c.set_material(0,surface)
    a.set_actor_scale3d(size);c.set_cast_shadow(False)
    if mat in ['Shafts','Glowworms']:c.set_translucent_sort_priority(-20)
put(u.PlayerStart,'Spectator',V(-620,0,180))
a=put(u.NiagaraActor,'Water Orb',V(0,0,0))
nc=a.get_component_by_class(u.NiagaraComponent)
sys=lib.load_asset(R+'NS_WaterOrb');assert sys
nc.set_asset(sys);nc.set_auto_activate(True);nc.modify()
for key,value in dict(Repeat=1.,Height=170.,StartAt=0.,Radius=1.,Intensity=1.).items():
    nc.set_variable_float('User.'+key,value)
nc.set_editor_property('bounds_scale',3.)
nc.reinitialize_system()
eye=V(-442,0,245)
look=u.MathLibrary.find_look_at_rotation(eye,V(0,0,104.))
cam=put(u.CameraActor,'Study camera',eye,look)
cam.set_editor_property('auto_activate_for_player',u.AutoReceiveInput.PLAYER0)
engine.set_level_viewport_camera_info(eye,look)
cc=cam.camera_component;cc.set_field_of_view(46.);cc.constrain_aspect_ratio=True;cc.aspect_ratio=1.
pp=cc.post_process_settings
for key,val in dict(depth_of_field_fstop=1.6,depth_of_field_min_fstop=.71,depth_of_field_focal_distance=451.,depth_of_field_sensor_width=36.,bloom_intensity=1.55,lens_flare_intensity=0.,vignette_intensity=.49,motion_blur_amount=0.,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,auto_exposure_bias=0.,auto_exposure_apply_physical_camera_exposure=False,film_grain_intensity=0.).items():
    pp.set_editor_property('override_'+key,True);pp.set_editor_property(key,val)
cc.post_process_settings=pp;cc.post_process_blend_weight=1.
assert level.save_current_level()
print(path,look,nc.get_asset().get_name())
