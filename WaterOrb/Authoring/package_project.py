"""Bundle distributable content only. Keep generated caches and source references out."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from motion import layers
root=Path(__file__).resolve().parents[1]
target=root/'Saved'/'WaterOrb_UE59.zip'
target.parent.mkdir(exist_ok=True)
files=[root/'WaterOrb.uproject',root/'使用说明.md',root/'.gitignore']
archived_previews={'ArcDetail.mp4','ArcComparison.png','ArcComparison.mp4','BeforeTaper.mp4'}
for folder in ['Authoring','Config','Content','Preview','SourceArt']:
    files.extend(p for p in (root/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in archived_previews)
with ZipFile(target,'w',compression=ZIP_DEFLATED,compresslevel=6) as archive:
    for path in sorted(files):
        archive.write(path, (Path('WaterOrb')/path.relative_to(root)).as_posix())
with ZipFile(target) as archive:
    assert archive.testzip() is None
    names=archive.namelist()
    for item in ['Content/WaterOrb/NS_WaterOrb.uasset','Content/WaterOrb/Demo/L_WaterOrb.umap','Content/WaterOrb/Demo/L_BlueHour.umap','Preview/TaperComparison.mp4','Preview/TaperDetail.mp4','Preview/TaperComparison.png','Preview/BeforeClose.mp4','Preview/SmoothComparison.mp4','Preview/SmoothDetail.mp4','Preview/SmoothComparison.png','Preview/ClosedOrbit.mp4','Preview/Comparison.mp4','Preview/WaterStudy.mp4','Preview/VortexDetail.mp4','Preview/OrbitDetail.mp4','Preview/Grid.mp4','Preview/WaterOrb.mp4','WaterOrb.uproject']:
        assert 'WaterOrb/'+item in names
    assert {Path(n).stem[3:] for n in names if '/Modules/NM_' in n}=={layer[0] for layer in layers}
    print(target,target.stat().st_size,'bytes',len(names),'files')
