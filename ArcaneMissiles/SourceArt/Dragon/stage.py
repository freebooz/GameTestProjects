import unreal as u, math, random
root='/Game/ArcaneMissiles'
demo=root+'/Demo'
variant=root+'/Dragon/Demo'
level_path=variant+'/L_AstralDrakes'
seq_path=variant+'/LS_AstralDrakes'
assets=u.EditorAssetLibrary
assets.make_directory(variant)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
ed=u.get_editor_subsystem(u.EditorActorSubsystem)
engine=u.get_editor_subsystem(u.UnrealEditorSubsystem)
if engine.get_editor_world().get_outermost().get_name()!=level_path:
    if assets.does_asset_exist(level_path):assert levels.load_level(level_path)
    else:assert levels.new_level(level_path,False)
objs={a.get_actor_label():a for a in ed.get_all_level_actors()}
def rot(pitch=0,yaw=0,roll=0):return u.Rotator(roll,pitch,yaw)
def actor(cls,loc,r,label):
    a=objs.get(label)
    if not a:a=ed.spawn_actor_from_class(cls,u.Vector(*loc),r,False)
    assert a,label
    a.set_actor_label(label);a.set_actor_location_and_rotation(u.Vector(*loc),r,False,False)
    return a
def mesh(label,path,loc,scale=(1,1,1),yaw=0,mat=None):
    a=actor(u.StaticMeshActor,loc,rot(yaw=yaw),label)
    sm=a.static_mesh_component;sm.set_static_mesh(assets.load_asset(path));a.set_actor_scale3d(u.Vector(*scale))
    if mat:sm.set_material(0,assets.load_asset(demo+'/'+mat))
    sm.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    return a
mesh('Glade', '/Engine/BasicShapes/Cube',(720,0,-15),(610,610,.30),mat='M_FernBank')
mesh('Adept','/Game/Frostbolt/Demo/SM_Adept',(-47,0,-4))
mesh('Practice dummy','/Game/Frostbolt/Demo/SM_TrainingDummy',(1474,0,0),yaw=177)
rng=random.Random(871);R=rng.uniform
for row in range(-4,3):
    for j in range(8):
        x=-740+415*j+R(-33,33);y=410*row+R(-30,30)
        s=R(.98,1.26);h=R(.11,.22) if row==0 else R(.67,1.25)
        mesh('Sedge %s %s'%(row,j),demo+'/SM_Sedge',(x,y,-.6),(s,s,h),yaw=R(-14,14))
for j in range(53):
    x=R(-750,2400);y=R(-1130,-338) if j<41 else R(480,795)
    scale=R(.5,2.2)
    mesh('Bracken %02d'%j,demo+'/SM_ForestFern',(x,y,0),(scale,scale,scale),yaw=R(-180,180))
for j in range(43):
    x=R(-650,2460);y=R(-1180,-440) if j<35 else R(620,900)
    size=R(.56,2.35)
    mesh('Moss stone %02d'%j,'/Engine/BasicShapes/Sphere',(x,y,-14.),(size,size*R(.51,.94),size*R(.33,.98)),yaw=R(0,180),mat='M_Lichen')
for j in range(72):
    x=R(-1850,3940);y=R(-2240,-760)
    if j>55:x=R(2150,3740);y=R(-800,1580)
    h=R(.68,1.83)
    mesh('Blackwood %02d'%j,demo+'/SM_Blackwood',(x,y,-4),(h,h,1.3*h),R(-180,180))
for j in range(52):
    x=R(-1500,3300);y=R(-2660,-1360)
    if j>39:x=R(2260,3500);y=R(-1050,920)
    mesh('Understory %02d'%j,demo+'/SM_Sedge',(x,y,-1.),(1.56,1.56,R(1.08,2.85)),R(-180,180))
def sun(label,pitch,yaw,col,intensity,shadow):
    a=actor(u.DirectionalLight,(0,0,480),rot(pitch,yaw),label)
    c=a.get_component_by_class(u.DirectionalLightComponent);c.set_mobility(u.ComponentMobility.MOVABLE);c.set_intensity(intensity);c.set_light_color(u.LinearColor(*col,1));c.set_cast_shadows(shadow)
sun('Moon',-53,-53,(.43,.57,1.),1.62,True)
sun('Silver rim',-28,121,(.55,.73,1.),1.18,False)
sun('Reflected sky',-38,-153,(.72,.62,.88),.30,False)
# Broken moonlight under the canopy and low, grazing light on each endpoint.
for name,xyz,radius,color,power in [
    ('Glade edge',(-126,108,227),428,(.74,.65,1.),391),
    ('Timber edge',(1565,149,267),490,(.95,.81,1.),775),
    ('Raking moon',(811,-364,412),870,(.20,.49,.97),1690),
    ('Far grove',(1398,-617,340),699,(.26,.54,.97),1790),
    ('Beech roots',(87,-815,241),522,(.33,.44,1.),770),
    ('Bracken light',(923,334,192),429,(.49,.67,.99),373)]:
    a=actor(u.PointLight,xyz,rot(),name)
    lamp=a.get_component_by_class(u.PointLightComponent)
    lamp.set_mobility(u.ComponentMobility.MOVABLE);lamp.set_attenuation_radius(radius)
    lamp.set_light_color(u.LinearColor(*color,1));lamp.set_intensity(power*.019);lamp.set_cast_shadows(False)
# Lower irregular boulders and fern groups frame the clear flight corridor.
for j,(x,y,z,s) in enumerate([(117,640,-31,1.32),(1140,600,-34,1.68),(206,-474,-47,1.82),(1364,-404,-48,2.05),(-108,-221,-39,1.54),(1530,427,-43,1.43),(502,511,-37,1.06),(1274,-417,-26,1.12)]):
    mesh('Fieldstone %02d'%j,'/Engine/BasicShapes/Sphere',(x,y,z),(s,s*.72,s*.91),yaw=R(-26,26),mat='M_Lichen')
for j,(x,y,h) in enumerate([(316,568,1.72),(787,581,1.88),(1277,509,1.46),(106,496,1.24),(548,519,1.06),(1403,-334,1.12),(201,-389,1.34),(-91,-183,1.36),(1145,487,1.42)]):
    mesh('Sward %02d'%j,demo+'/SM_ForestFern',(x,y,0),(h,h,h),yaw=R(-180,180))
def view(name,eye,aim,fov,active):
    ang=u.MathLibrary.find_look_at_rotation(u.Vector(*eye),u.Vector(*aim))
    cam=actor(u.CameraActor,eye,ang,name)
    comp=cam.camera_component;comp.field_of_view=fov;comp.aspect_ratio=16/9;comp.constrain_aspect_ratio=True
    pp=comp.post_process_settings
    for k,val in dict(bloom_intensity=.39,lens_flare_intensity=0.,vignette_intensity=.39,motion_blur_amount=0.,film_grain_intensity=0.,tone_curve_amount=.54,blue_correction=0.,expand_gamut=0.,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,auto_exposure_bias=0.,auto_exposure_apply_physical_camera_exposure=False).items():
        pp.set_editor_property("override_"+k,True);pp.set_editor_property(k,val)
    comp.post_process_settings=pp;comp.post_process_blend_weight=1.
    cam.set_editor_property('auto_activate_for_player',u.AutoReceiveInput.PLAYER0 if active else u.AutoReceiveInput.DISABLED)
    if active:
        engine.set_level_viewport_camera_info(u.Vector(*eye),ang)
    return cam
cams=[view('Full channel',(458,1950,1040),(687,0,144),46.7,True),
      view('Flight study',(407,1180,683),(447,0,160),49.7,False),
      view('On approach',(-551,968,893),(523,0,112),56,False)]
actor(u.PlayerStart,(-660,350,210),rot(),'Player start')
seq=assets.load_asset(seq_path) if assets.does_asset_exist(seq_path) else u.AssetToolsHelpers.get_asset_tools().create_asset('LS_AstralDrakes',variant,u.LevelSequence,u.LevelSequenceFactoryNew())
while seq.get_bindings():seq.get_bindings()[0].remove()
for tr in list(seq.get_tracks()):seq.remove_track(tr)
seq.set_display_rate(u.FrameRate(30,1));seq.set_playback_start(0);seq.set_playback_end(360)
shot=seq.add_track(u.MovieSceneCameraCutTrack)
for i,cam in enumerate(cams):
    bind=seq.add_possessable(cam)
    cut=shot.add_section();cut.set_range(i*120,(i+1)*120);cut.set_camera_binding_id(seq.get_binding_id(bind))
for i in range(3):
    effect=actor(u.NiagaraActor,(0,0,119),rot(),'Astral Drakes' if i==0 else 'Astral Drakes '+str(i+1))
    nc=effect.get_component_by_class(u.NiagaraComponent)
    nc.set_asset(assets.load_asset(root+'/Dragon/NS_AstralDrakes'));nc.set_auto_activate(False);nc.set_seek_delta(1/60);nc.set_can_render_while_seeking(True);nc.deactivate()
    parent=seq.add_possessable(effect);child=seq.add_possessable(nc);child.set_parent(parent)
    track=child.add_track(u.MovieSceneNiagaraSystemTrack)
    sec=track.add_section();sec.set_range(i*120+5,(i+1)*120-2)
    sec.set_age_update_mode(u.NiagaraAgeUpdateMode.DESIRED_AGE)
    sec.set_section_end_behavior(u.NiagaraSystemSpawnSectionEndBehavior.DEACTIVATE)
    sec.set_allow_scalability(False)
director=actor(u.LevelSequenceActor,(0,0,0),rot(),'Spell replay')
director.set_sequence(seq);settings=director.playback_settings;settings.auto_play=True
settings.loop_count=u.MovieSceneSequenceLoopCount(-1);director.set_editor_property('playback_settings',settings)
assert assets.save_loaded_asset(seq,False);assert levels.save_current_level()
print('Level and shots saved',len(ed.get_all_level_actors()))
