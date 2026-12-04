"""Check saved effect bindings against the scripts, and report system diagnostics."""
from rpc import check,ni,here
from motion import layers
import json

check()
system='/Game/WaterOrb/NS_WaterOrb'
actual={item['name'] for item in ni('list_emitters',asset_path=system)['emitters']}
assert actual=={layer[0] for layer in layers},actual
for name,_,material,shape,source in layers:
    path='/Game/WaterOrb/Modules/NM_'+name
    loaded=ni('get_custom_hlsl_text',script_path=path)['hlsl']
    assert loaded.strip().replace('\r','')==source.strip().replace('\r',''),name
    renderer=ni('list_renderers',asset_path=system,emitter=name)['renderers'][0]
    assert renderer['type']==('mesh' if shape else 'sprite'), (name,renderer)
    assert renderer['material'].split('.')[0]==material, (name,renderer)
ni('request_compile',asset_path=system)
diag=ni('get_system_diagnostics',asset_path=system,compile_first=True)
assert not diag['error_count'] and not diag['warning_count'],diag
scripts=[s for e in diag['emitter_stats'] for s in e['scripts']]
assert all(s['valid'] and s['compile_status']=='UpToDate' for s in scripts),scripts
print('Verified',len(actual),'emitters,',len(scripts),'valid scripts, errors',diag['error_count'],'warnings',diag['warning_count'])
(here.parent/'Saved/VerifiedWater.json').write_text(json.dumps(diag,indent=2))
