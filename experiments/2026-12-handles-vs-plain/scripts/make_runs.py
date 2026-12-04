"""Build the 18 single-pass run folders under <EXP>/<runs_dir>. Usage: make_runs.py <EXP> <runs_dir>"""
import sys, os, shutil
E, RD = sys.argv[1], sys.argv[2]
plan = {'c0': ('C0.md', 3), 'h1': ('H1.md', 6), 'p1': ('P1.md', 3), 'h2p2': ('H2-pass2.md', 3), 'p2p2': ('P2-pass2.md', 3)}
DROP = ('test_sqlite_versions.py', 'test_release_migrations.py', 'build_sqlite.sh', 'test.dockerfile')
for cond, (tpl, n) in plan.items():
    t = open(f'{E}/prompts/{tpl}').read()
    for r in range(1, n + 1):
        d = f'{E}/{RD}/{cond}-r{r}'
        if os.path.exists(d): shutil.rmtree(d)
        shutil.copytree(f'{E}/litequeue-planted', f'{d}/code')
        for x in DROP:
            p = f'{d}/code/tests/{x}'
            if os.path.exists(p): os.remove(p)
        w = f'{d}/python'
        open(w, 'w').write(f'#!/bin/sh\nPYTHONPATH="{d}/code/src" exec "{E}/venv/bin/python" "$@"\n'); os.chmod(w, 0o755)
        p = t.replace('{{TARGET_DIR}}', f'{d}/code').replace('{{PYTHON}}', w).replace('{{OUTPUT_FILE}}', f'{d}/review.json')
        assert '{{' not in p
        open(f'{d}/instructions.md', 'w').write(p)
print(sorted(os.listdir(f'{E}/{RD}')))
