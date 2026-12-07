import unreal as u
from pathlib import Path
art='/Game/ArcaneMissiles/Starwake/Art'
assets=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools();ml=u.MaterialEditingLibrary
assets.make_directory(art)
def node(m,c,x,y,**values):
    n=ml.create_material_expression(m,c,x,y)
    for k,v in values.items():n.set_editor_property(k,v)
    return n
def custom(m,code,inputs,out,x=0,y=0):
    n=node(m,u.MaterialExpressionCustom,x,y,code=code,output_type=out)
    pins=[]
    for name,src in inputs:
        q=u.CustomInput();q.import_text('(InputName="'+name+'")');pins.append(q)
    n.set_editor_property('inputs',pins)
    for name,src in inputs:assert ml.connect_material_expressions(src,'',n,name)
    return n
def material(name,mode):
    path=art+'/'+name
    m=assets.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(name,art,u.Material,u.MaterialFactoryNew())
    ml.delete_all_material_expressions(m)
    m.set_editor_property('blend_mode',mode);m.set_editor_property('two_sided',True)
    m.set_editor_property('used_with_niagara_sprites',True);m.set_editor_property('used_with_niagara_ribbons',True)
    return m
def save(m):ml.recompile_material(m);assert assets.save_loaded_asset(m,False)
def glow(name,code,mode=u.BlendMode.BLEND_ADDITIVE):
    m=material(name,mode);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    inp=[('UV',node(m,u.MaterialExpressionTextureCoordinate,-740,-180)),('Tint',node(m,u.MaterialExpressionParticleColor,-740,-40)),('Age01',node(m,u.MaterialExpressionParticleRelativeTime,-740,100))]
    # ParticleColor's main output is RGB; explicitly compose its alpha.
    pc=inp[1][1];ap=node(m,u.MaterialExpressionAppendVector,-510,-45)
    assert ml.connect_material_expressions(pc,'RGB',ap,'A') and ml.connect_material_expressions(pc,'A',ap,'B')
    inp[1]=('Tint',ap)
    if name=='M_SW_Crown':
        tex=node(m,u.MaterialExpressionTextureObject,-740,310,texture=assets.load_asset('/Game/ArcaneMissiles/Dragon/Art/T_WyrmCrown'))
        inp.append(('HeadTex',tex))
    sh=custom(m,code,inp,u.CustomMaterialOutputType.CMOT_FLOAT4)
    for rgb,prop in [(True,u.MaterialProperty.MP_EMISSIVE_COLOR),(False,u.MaterialProperty.MP_OPACITY)]:
        msk=node(m,u.MaterialExpressionComponentMask,270,0 if rgb else 128,r=rgb,g=rgb,b=rgb,a=not rgb)
        assert ml.connect_material_expressions(sh,'',msk,'') and ml.connect_material_property(msk,'',prop)
    save(m)
