"""Export a standalone project with its own start map. Leave the host project's config in place."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json, hashlib
root=Path(__file__).resolve().parents[2]
preview=root/'Preview'/'Starwake'
config=root/'SourceArt'/'Starwake'/'ConfigTemplate'
pack=preview/'ArcaneMissiles_Starwake_UE59.zip'
with ZipFile(pack,'w',ZIP_DEFLATED,compresslevel=5) as z:
    def add(path):
        z.write(path,'ArcaneMissiles/'+path.relative_to(root).as_posix())
    for path in list(root.glob('README*.md'))+[root/'Run_Starwake.cmd',root/'.gitignore']:add(path)
    for sub,kinds in [('Content',{'.uasset','.umap'}),('SourceArt',{'.py','.png','.ini'}),('Preview/Starwake',{'.png','.mp4','.json'})]:
        for path in sorted((root/sub).rglob('*')):
            if path.is_file() and path.suffix.lower() in kinds:add(path)
    project=json.loads((root/'ArcaneMissiles.uproject').read_text(encoding='utf-8-sig'))
    project['Description']='Starwake | Astral Drakes | Arcane Missiles'
    z.writestr('ArcaneMissiles/ArcaneMissiles.uproject',json.dumps(project,indent=2))
    for name in ('DefaultEngine.ini','DefaultInput.ini'):
        data=(config/name).read_bytes()
        assert b'SecurityToken' not in data
        z.writestr('ArcaneMissiles/Config/'+name,data)
with ZipFile(pack) as z:
    assert z.testzip() is None
    assert len(set(z.namelist()))==len(z.namelist())
    assert not any(x for x in z.namelist() if 'Saved/' in x or '__pycache__' in x or x.endswith('.csv'))
    assert b'/Game/ArcaneMissiles/Starwake/Demo/L_Starwake' in z.read('ArcaneMissiles/Config/DefaultEngine.ini')
    for path in (root/'Content').rglob('*'):
        if path.is_file():
            assert z.read('ArcaneMissiles/'+path.relative_to(root).as_posix())==path.read_bytes()
    print(pack,len(z.namelist()),'members',pack.stat().st_size,'bytes',hashlib.sha256(pack.read_bytes()).hexdigest())
