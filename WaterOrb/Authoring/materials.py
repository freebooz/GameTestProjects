"""Author the independent material graphs with Unreal's material editing library."""
import unreal as u
from pathlib import Path
home=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
A='/Game/WaterOrb/Art/'
lib=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
ml=u.MaterialEditingLibrary
MP=u.MaterialProperty
BM=u.BlendMode
lib.make_directory(A)
if not lib.does_asset_exist(A+'T_Currents'):
    task=u.AssetImportTask()
    task.filename=str(home/'SourceArt/T_Currents.png')
    task.destination_path=A[:-1];task.automated=True;task.save=False
    tools.import_asset_tasks([task])
    tex=lib.load_asset(A+'T_Currents')
    tex.set_editor_property('srgb',False)
    tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
    assert lib.save_loaded_asset(tex,False)

def mat(name,shader,mode='add',movement=''):
    path=A+'M_'+name
    m=lib.load_asset(path) if lib.does_asset_exist(path) else tools.create_asset('M_'+name,A[:-1],u.Material,u.MaterialFactoryNew())
    ml.delete_all_material_expressions(m)
    m.set_editor_property('blend_mode',dict(air=BM.BLEND_ADDITIVE,add=BM.BLEND_ADDITIVE,alpha=BM.BLEND_TRANSLUCENT,opaque=BM.BLEND_OPAQUE)[mode])
    m.set_editor_property('two_sided',name not in ['Globe','Ribbon'])
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    if mode not in ['opaque','air']:
        m.set_editor_property('used_with_niagara_sprites',True)
        m.set_editor_property('used_with_niagara_mesh_particles',True)
        m.set_editor_property('translucency_pass',u.MaterialTranslucencyPass.MTP_AFTER_DOF if name in ['Globe','Lace','Pearl','Ribbon','Filament','Spray','Bubble','Gossamer'] else u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
    def node(c,x,y,**kw):
        q=ml.create_material_expression(m,getattr(u,'MaterialExpression'+c),x,y)
        for k,v in kw.items():q.set_editor_property(k,v)
        return q
    def link(a,out,b,inp):assert ml.connect_material_expressions(a,out,b,inp),(name,out,inp)
    def custom(label,code,ins,y,out,x=-340):
        pins=[]
        for key in ins:
            p=u.CustomInput();p.set_editor_property('input_name',key);pins.append(p)
        sh=node('Custom',x,y,inputs=pins,description=label,code=code,output_type=out)
        for k,v in ins.items():link(v,'',sh,k)
        return sh
    ins=dict(UV=node('TextureCoordinate',-780,-450))
    if mode not in ['opaque','air']:
        pc=node('ParticleColor',-1080,-170);ap=node('AppendVector',-770,-150)
        link(pc,'RGB',ap,'A');link(pc,'A',ap,'B');ins['Tint']=ap
    if 'FlowSampler' in shader:
        ins['Flow']=node('TextureObjectParameter',-820,70,parameter_name='Current field',texture=lib.load_asset(A+'T_Currents'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    if 'Clock' in shader:ins['Clock']=node('Time',-820,235)
    if 'Pws' in shader:ins['Pws']=node('WorldPosition',-790,350)
    if 'Eye' in shader:ins['Eye']=node('CameraVectorWS',-790,510)
    if 'Nrm' in shader:ins['Nrm']=node('PixelNormalWS',-790,680)
    if name=='SpiralLip':
        ins['CrestGain']=node('ScalarParameter',-1170,895,parameter_name='Crest highlights',default_value=1.14,slider_min=0.,slider_max=2.)
    if name=='Vortex':
        ins['FilmGain']=node('ScalarParameter',-1170,716,parameter_name='Water film opacity',default_value=.92,slider_min=0.,slider_max=1.5)
        ins['RefractionGain']=node('ScalarParameter',-1170,925,parameter_name='Ripple refraction',default_value=1.12,slider_min=0.,slider_max=2.)
        off=custom('Surface refraction',poolOffset,{k:ins[k] for k in ['UV','Tint','Flow','RefractionGain']},950,u.CustomMaterialOutputType.CMOT_FLOAT2)
        sc=node('SceneColor',-60,895,input_mode=u.MaterialSceneAttributeInputMode.OFFSET_FRACTION)
        link(off,'',sc,'')
        ins['Behind']=sc
    elif name=='Ribbon':
        ins['Centre']=node('ParticlePositionWS',-1100,514)
        ins['GlassGain']=node('ScalarParameter',-1170,706,parameter_name='Stream body opacity',default_value=1.,slider_min=0.,slider_max=2.)
        ins['SilkGain']=node('ScalarParameter',-1170,885,parameter_name='Silver glints',default_value=.96,slider_min=0.,slider_max=2.)
        ins['LensGain']=node('ScalarParameter',-1170,1064,parameter_name='Stream refraction',default_value=.92,slider_min=0.,slider_max=2.)
        startWidth=node('ScalarParameter',-1490,1270,parameter_name='Stream head width',default_value=1.25,slider_min=.2,slider_max=1.8)
        endWidth=node('ScalarParameter',-1490,1440,parameter_name='Stream tail width',default_value=.36,slider_min=.18,slider_max=1.8)
        width=custom('Head to tail width',streamWidth,dict(UV=ins['UV'],Tint=ins['Tint'],HeadWidth=startWidth,TailWidth=endWidth),1280,u.CustomMaterialOutputType.CMOT_FLOAT1,x=-960)
        lensInputs={k:ins[k] for k in ['UV','Nrm','Eye','Flow','Tint','LensGain']}
        lensInputs['WidthFactor']=width
        off=custom('Curved stream lens',orbitOffset,lensInputs,950,u.CustomMaterialOutputType.CMOT_FLOAT2)
        sc=node('SceneColor',-60,895,input_mode=u.MaterialSceneAttributeInputMode.OFFSET_FRACTION)
        link(off,'',sc,'')
        ins['Behind']=sc
    elif 'Behind' in shader:
        # Screen-space water lens. The small offset leaves the surrounding set stable.
        off=custom('Refracted view',"""
float3 right=normalize(cross(Eye,float3(0.,0.,1.))+.00001);
float3 up=normalize(cross(right,Eye));
float mu=saturate(dot(normalize(Nrm),Eye));
float2 xy=float2(dot(Nrm,right),-dot(Nrm,up));
float2 w=Texture2DSample(Flow,FlowSampler,UV*float2(2.,1.)+float2(-.16,.049)*Tint.r).rg-.5;
return (-xy*(.036+.046*(1.-mu))+.025*w)*smoothstep(0.,.24,mu);
""",{k:ins[k] for k in ['UV','Nrm','Eye','Flow','Tint']},950,u.CustomMaterialOutputType.CMOT_FLOAT2)
        sc=node('SceneColor',-60,895,input_mode=u.MaterialSceneAttributeInputMode.OFFSET_FRACTION)
        link(off,'',sc,'')
        ins['Behind']=sc

    sh=custom(name,shader,ins,-310,u.CustomMaterialOutputType.CMOT_FLOAT4)
    for rgb,prop in [(True,MP.MP_EMISSIVE_COLOR),(False,MP.MP_OPACITY)]:
        if not rgb and mode=='opaque':continue
        mask=node('ComponentMask',65,-320 if rgb else -125,r=rgb,g=rgb,b=rgb,a=not rgb)
        link(sh,'',mask,'')
        assert ml.connect_material_property(mask,'',prop)
    if movement:
        vi=dict(UV=ins['UV'],Tint=ins['Tint'],NormalWS=node('VertexNormalWS',-730,1020))
        if name=='Ribbon':vi.update(Centre=ins['Centre'],Pws=ins['Pws'],WidthFactor=width)
        wobble=custom('Surface displacement',movement,vi,760,u.CustomMaterialOutputType.CMOT_FLOAT3)
        assert ml.connect_material_property(wobble,'',MP.MP_WORLD_POSITION_OFFSET)
    ml.recompile_material(m)
    assert lib.save_loaded_asset(m,False)
    print(name)
exec((home/'Authoring'/'water.py').read_text('utf8'))
