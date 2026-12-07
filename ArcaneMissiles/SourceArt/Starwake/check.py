from client import *
from motion import build
guard()
for lite in [False,True]:
    name='NS_Starwake'+('_Lite' if lite else '')
    a=ROOT+'/'+name
    d=ni('get_system_diagnostics',a,compile_first=True)
    assert d['warning_count']==d['error_count']==0 and not d['has_issues'],d['errors']
    assert all(s['valid'] and s['compile_status']=='UpToDate' for e in d['emitter_stats'] for s in e['scripts'])
    assert sorted(e['emitter'] for e in d['emitter_stats'])==sorted(e[0] for e in build(lite))
    print(name,len(d['emitter_stats']),'emitters',sum(len(e['scripts']) for e in d['emitter_stats']),'scripts',sum(e[1] for e in build(lite)),'burst slots')
    print(ni('save_system',a))
    (PROJECT/'Saved'/'Starwake').mkdir(exist_ok=True)
    (PROJECT/'Saved'/'Starwake'/(name+'.json')).write_text(json.dumps(d,indent=2))
    result=call('editor','run_python',command="""import unreal as u
lib=u.EditorAssetLibrary
reg=u.AssetRegistryHelpers.get_asset_registry()
opt=u.AssetRegistryDependencyOptions()
opt.set_editor_property('include_hard_package_references',True)
opt.set_editor_property('include_soft_package_references',True)
pending=['"""+a+"""']
seen=set()
while pending:
    x=pending.pop()
    if x in seen:continue
    assert lib.does_asset_exist(x),x
    assert x.startswith('/Game/ArcaneMissiles/Starwake/') or x=='/Game/ArcaneMissiles/Dragon/Art/T_WyrmCrown',x
    assert '/Demo/' not in x
    seen.add(x)
    pending+=[str(z) for z in reg.get_dependencies(x,opt) if str(z).startswith('/Game/')]
print(sorted(seen))
assert lib.load_asset('/Game/ArcaneMissiles/Starwake/Demo/LS_Starwake').get_playback_end()==360
""",unattended=True)
    print(result)
    assert result['success']
