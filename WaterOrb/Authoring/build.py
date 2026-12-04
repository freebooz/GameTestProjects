from rpc import *
from motion import layers,order
ROOT='/Game/WaterOrb/'
def build(title,layers):
    asset=ROOT+'NS_'+title
    def action(op,**args):return ni(op,asset_path=asset,**args)
    if not (here.parent/'Content'/'WaterOrb'/('NS_'+title+'.uasset')).exists():
        try:action('list_emitters')
        except RuntimeError:ni('create_system',save_path=asset)
    existing={v['name'] for v in action('list_emitters')['emitters']}
    defaults={'Height':170.,'Intensity':1.,'Radius':1.,'Repeat':1.,'StartAt':0.}
    params=action('get_user_parameters')
    for key,value in defaults.items():
        v=isinstance(value,tuple)
        raw=json.dumps(dict(zip('xyz',value)) if v else value)
        if key not in str(params):action('add_user_parameter',name='User.'+key,type='vec3' if v else 'float',default=raw)
        action('set_parameter_default',parameter='User.'+key,value=raw)
    for name,qty,mat,mesh,hlsl in layers:
        if len(sys.argv)>1 and name not in sys.argv[1:]:continue
        mod='NM_'+name;path=ROOT+'Modules/'+mod
        try:cur=ni('get_custom_hlsl_text',script_path=path)
        except RuntimeError:cur={}
        changed=hlsl.strip()!=cur.get('hlsl','').strip()
        if not cur:ni('create_module_from_hlsl',name=mod,save_path=path,hlsl=hlsl,description='Local-space '+name+'. Units in centimetres.')
        elif changed:ni('set_custom_hlsl_text',script_path=path,hlsl=hlsl)
        if name not in existing:action('add_emitter',emitter_asset='/Niagara/DefaultAssets/Templates/Emitters/SimpleSpriteBurst',name=name)
        def em(op,**args):return action(op,emitter=name,**args)
        def val(m,k,v):em('set_module_input_value',module_node=m,input=k,value=str(v))
        em('set_emitter_property',property='bLocalSpace',value='true')
        em('set_static_switch_value',module_node='EmitterState',input='Loop Behavior',value='NewEnumerator1')
        val('EmitterState','Loop Duration',3600.)
        val('SpawnBurst_Instantaneous','Spawn Count',qty)
        em('set_static_switch_value',module_node='InitializeParticle',input='Lifetime Mode',value='NewEnumerator0')
        val('InitializeParticle','Lifetime',3600.)
        # Keep the age calculation directly upstream of the custom motion module.
        modules=json.loads(em('get_ordered_modules')['result'])
        update=[m for m in modules if m['usage']=='particle_update']
        assert update and update[0]['function_name']=='ParticleState',update
        if changed or [m['function_name'] for m in update[1:]]!=[mod]:
            assert all(m['function_name'] in (mod,'ScaleColor','SolveForcesAndVelocity') for m in update[1:]),update
            for m in reversed(update[1:]):em('remove_module',module_node=m['node_guid'])
            em('add_module',usage='particle_update',module_script=path)
        kind='mesh' if mesh else 'sprite'
        rends=em('list_renderers')['renderers']
        if rends and rends[0]['type']!=kind:em('remove_renderer',renderer_index=0);rends=[]
        if not rends:em('add_renderer',**{'class':kind.title()})
        if mesh:em('set_renderer_mesh',renderer_index=0,mesh=mesh)
        em('set_renderer_material',renderer_index=0,material=mat)
        hint=order.get(name,0)
        em('set_renderer_property',renderer_index=0,property='SortOrderHint',value=str(hint))
        print(title,name,flush=True)
    action('request_compile')
    diag=action('get_system_diagnostics',compile_first=True)
    (here.parent/'Saved'/(title+'.json')).write_text(json.dumps(diag,indent=2))
    print(title,diag['error_count'],diag['warning_count'],str(diag.get('errors'))[:900],flush=True)
    assert not diag['error_count']
    action('save_system')

if __name__=='__main__':
    check()
    for title,items in [('WaterOrb',layers),]:
        if len(sys.argv)==1 or any(x[0] in sys.argv[1:] for x in items):build(title,items)
    script("import unreal as u\nfor s in u.EditorAssetLibrary.list_assets('/Game/WaterOrb/Modules',True,False):assert u.EditorAssetLibrary.save_asset(s,False)")
