#!/usr/bin/env python3
"""Create a reproducible ZIP of authored template source/docs and generated site.
No network, registry, dependency installation, or release publication.
"""
import argparse,hashlib,json,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TOP_FILES={'README.md','LICENSE','NOTICE.md','SECURITY.md','CONTRIBUTING.md','CODE_OF_CONDUCT.md','CHANGELOG.md','SUPPORT.md','.gitignore'}
TOP_DIRS={'src','tools','site','docs','.github'}
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    dest=args.output.resolve();dest.mkdir(parents=True,exist_ok=False)
    paths=[]
    for name in sorted(TOP_FILES):
        p=ROOT/name
        if p.is_file() and not p.is_symlink():paths.append(p)
        else:raise RuntimeError('Required release file missing: '+name)
    for name in sorted(TOP_DIRS):
        for p in sorted((ROOT/name).rglob('*')):
            if p.is_symlink():raise RuntimeError('Symlink rejected')
            if p.is_file():
                if '__pycache__' in p.parts or p.suffix in {'.pyc','.log'}:continue
                paths.append(p)
    records={};archive=dest/'margin-press-casebook.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(paths,key=lambda p:p.relative_to(ROOT).as_posix()):
            relative=p.relative_to(ROOT).as_posix();value=p.read_bytes()
            if len(value)>2_000_000:raise RuntimeError('Unexpected oversized asset: '+relative)
            info=zipfile.ZipInfo('margin-press-casebook/'+relative,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
            z.writestr(info,value);records[relative]={'sha256':hashlib.sha256(value).hexdigest(),'size':len(value)}
    digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    (dest/'SHA256SUMS').write_text(digest+'  '+archive.name+'\n')
    (dest/'manifest.json').write_text(json.dumps({'format':'margin-press-casebook-release/1','archive':archive.name,'sha256':digest,'files':records},indent=2,sort_keys=True)+'\n')
    print(f'Created deterministic release ZIP containing {len(records)} reviewed source/site/docs files, SHA256 {digest}')
if __name__=='__main__':main()
