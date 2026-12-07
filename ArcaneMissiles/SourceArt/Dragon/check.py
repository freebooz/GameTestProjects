"""Validate the saved system, not just the authoring commands."""
from client import *
guard()
system=ROOT+'/NS_AstralDrakes'
d=ni('get_system_diagnostics',system,compile_first=True)
assert len(d['emitter_stats'])==11 and d['warning_count']==0 and not d['has_issues'],d
assert all(s['valid'] and s['compile_status']=='UpToDate' for e in d['emitter_stats'] for s in e['scripts'])
print('11 emitters, 22 valid scripts, no warnings or errors')
print(str(ni('get_user_parameters',system))[:1300])
res=call('editor','run_python',command="""import unreal as u
lib=u.EditorAssetLibrary
reg=u.AssetRegistryHelpers.get_asset_registry()
opt=u.AssetRegistryDependencyOptions()
opt.set_editor_property('include_hard_package_references',True)
opt.set_editor_property('include_soft_package_references',True)
pending=['/Game/ArcaneMissiles/Dragon/NS_AstralDrakes']
seen=set()
while pending:
    a=pending.pop()
    if a in seen:continue
    seen.add(a)
    assert lib.does_asset_exist(a),a
    deps=[str(x) for x in reg.get_dependencies(a,opt) if str(x).startswith('/Game/')]
    pending+=deps
print('VFX package dependencies',sorted(seen))
assert all(x.startswith('/Game/ArcaneMissiles/Dragon/') and '/Demo/' not in x for x in seen)
seq=lib.load_asset('/Game/ArcaneMissiles/Dragon/Demo/LS_AstralDrakes')
assert seq.get_playback_end()==360
print('Length',seq.get_playback_end(),'Bindings',len(seq.get_bindings()))
""",unattended=True)
print(res)
assert res.get('success')
(PROJECT/'Saved'/'DragonDiagnostics.json').write_text(json.dumps(d,indent=2))
