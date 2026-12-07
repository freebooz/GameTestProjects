from client import *
from motion import build
guard()
S=ROOT+'/'
lite='--lite' in sys.argv
a=S+('NS_Starwake_Lite' if lite else 'NS_Starwake')
revision='NM_SW_'
template='/Niagara/DefaultAssets/Templates/Emitters/SimpleSpriteBurst'
def checked(r):
    if isinstance(r,dict) and (r.get('success') is False or r.get('error')):raise RuntimeError(r)
    return r
try:existing={e['name'] for e in ni('list_emitters',a)['emitters']}
except RuntimeError:
    checked(call('niagara','create_system',save_path=a));existing=set()
params=ni('get_user_parameters',a)
for key,val in dict(AimOffset=dict(x=1450,y=0,z=-9),ArcSpread=247.,FlightSeconds=1.084,Radiance=1.,DragonScale=1.,Opacity=1.,HueBias=0.,Undulation=.89,TrailStrength=.94,ReleaseWindow=4.).items():
    if key not in str(params):
        checked(ni('add_user_parameter',a,name='User.'+key,type='vec3' if key=='AimOffset' else 'float',default=json.dumps(val)))
    checked(ni('set_parameter_default',a,parameter='User.'+key,value=json.dumps(val)))
for nm,count,kind,material,code in build(lite):
    print(nm,flush=True)
    mod=revision+('FinsLite' if lite and nm=='ScaleMantles' else nm)
    path=S+'Modules/'+mod
    try:current=call('niagara','get_custom_hlsl_text',script_path=path)
    except RuntimeError:current={}
    if not current:checked(call('niagara','create_module_from_hlsl',name=mod,save_path=path,hlsl=code,description='Local space arcane channel | '+nm))
    elif code.strip()!=current['hlsl'].strip():raise ValueError('Use a fresh module name for revised HLSL: '+mod)
    if nm not in existing:checked(ni('add_emitter',a,emitter_asset=template,name=nm))
    def op(act,**args):return checked(ni(act,a,emitter=nm,**args))
    def val(module,k,v):return op('set_module_input_value',module_node=module,input=k,value=str(v))
    def sw(module,k,v):return op('set_static_switch_value',module_node=module,input=k,value=v)
    def rp(k,v):return op('set_renderer_property',renderer_index=0,property=k,value=str(v))
    op('set_emitter_property',property='bLocalSpace',value='true')
    sw('EmitterState','Loop Behavior','NewEnumerator1');val('EmitterState','Loop Duration',3.95)
    val('SpawnBurst_Instantaneous','Spawn Count',count)
    sw('InitializeParticle','Lifetime Mode','NewEnumerator0');val('InitializeParticle','Lifetime',3.9)
    for built in ['ScaleColor','SolveForcesAndVelocity']:
        op('set_module_enabled',module_node=built,enabled=False)
    mods=json.loads(op('get_ordered_modules')['result'])
    if not any(x['function_name']==mod for x in mods):op('add_module',usage='particle_update',module_script=path)
    rends=op('list_renderers')['renderers']
    if rends and rends[0]['type']!=kind:op('remove_renderer',renderer_index=0);rends=[]
    if not rends:op('add_renderer',**{'class':kind.title()})
    if kind=='light':
        rp('bUseInverseSquaredFalloff','false');rp('DefaultExponent',2.4);rp('RadiusScale',1.0);rp('bAlphaScalesBrightness','false')
    else:
        op('set_renderer_material',renderer_index=0,material=S+'Art/M_SW_'+material)
        if nm=='ScaleMantles':rp('SortOrderHint',3)
        if nm=='CrownedHeads':
            rp('Alignment','VelocityAligned')
            rp('SortOrderHint',10)
    checked(ni('save_system',a))
checked(ni('request_compile',a))
d=ni('get_system_diagnostics',a,compile_first=True)
(PROJECT/'Saved'/('Starwake/'+a.split('/')[-1]+'.json')).write_text(json.dumps(d,indent=2))
print(d.get('error_count'),d.get('warning_count'),str(d.get('errors'))[:1500])
checked(ni('save_system',a))
print(call('editor','run_python',command="""import unreal as u
for s in u.EditorAssetLibrary.list_assets('/Game/ArcaneMissiles/Starwake/Modules',True,False):
    if 'NM_SW_' in s:assert u.EditorAssetLibrary.save_asset(s,False)
""",unattended=True))

assert not d['has_issues'] and len(d['emitter_stats'])==(5 if lite else 11), d['errors']
