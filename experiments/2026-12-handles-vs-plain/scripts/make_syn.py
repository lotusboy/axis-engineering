import sys, os, shutil
E, sid, a, b = sys.argv[1:5]
RD = sys.argv[5] if len(sys.argv) > 5 else 'runs'
d=f'{E}/{RD}/{sid}'
if os.path.exists(d): shutil.rmtree(d)
shutil.copytree(f'{E}/litequeue-planted', f'{d}/code')
for x in ('test_sqlite_versions.py','test_release_migrations.py','build_sqlite.sh','test.dockerfile'):
    p=f'{d}/code/tests/{x}'
    if os.path.exists(p): os.remove(p)
shutil.copy(f'{E}/{RD}/{a}/review.json', f'{d}/review-a.json')
shutil.copy(f'{E}/{RD}/{b}/review.json', f'{d}/review-b.json')
w=f'{d}/python'
open(w,'w').write(f'#!/bin/sh\nPYTHONPATH="{d}/code/src" exec "{E}/venv/bin/python" "$@"\n'); os.chmod(w,0o755)
t=open(f'{E}/prompts/synthesis.md').read()
p=(t.replace('{{TARGET_DIR}}',f'{d}/code').replace('{{PYTHON}}',w).replace('{{OUTPUT_FILE}}',f'{d}/review.json')
    .replace('{{REVIEW_A}}',f'{d}/review-a.json').replace('{{REVIEW_B}}',f'{d}/review-b.json'))
assert '{{' not in p
open(f'{d}/instructions.md','w').write(p)
open(f'{d}/inputs.txt','w').write(f'A={a}\nB={b}\n')
print(sid,'ok')
