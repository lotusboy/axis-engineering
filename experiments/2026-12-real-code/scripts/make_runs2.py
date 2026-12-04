"""Build run folders for one target. Usage: make_runs2.py <E2> <target> <setup_desc>
setup_desc replaces 'a small Python library'. Creates c0-r1..6, h1-r1..3, h2p2-r1..3."""
import sys, os, shutil
E2, T, desc = sys.argv[1:4]
OLD = "The code is a copy of a small Python library in {{TARGET_DIR}}. You may read any file there, and you may run its tests or small scripts with {{PYTHON}} (pytest is installed)."
NEW = f"The code is a copy of {desc} in {{{{TARGET_DIR}}}}. You may read any file there. Do not run any code."
plan = {'c0': ('C0.md', 6), 'h1': ('H1.md', 3), 'h2p2': ('H2-pass2.md', 3)}
for cond, (tpl, n) in plan.items():
    t = open(f'{E2}/prompts/{tpl}').read()
    assert t.count(OLD) == 1, tpl
    t = t.replace(OLD, NEW).replace('path/to/file.py:42', 'path/to/file:42')
    for r in range(1, n + 1):
        d = f'{E2}/{T}/runs/{cond}-r{r}'
        assert not os.path.exists(d), d
        shutil.copytree(f'{E2}/{T}/snapshot', f'{d}/code')
        p = t.replace('{{TARGET_DIR}}', f'{d}/code').replace('{{OUTPUT_FILE}}', f'{d}/review.json')
        assert '{{' not in p
        open(f'{d}/instructions.md', 'w').write(p)
print(sorted(os.listdir(f'{E2}/{T}/runs')))
