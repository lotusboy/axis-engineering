"""Build one merge folder. Usage: make_syn2.py <E2> <target> <sid> <run_a> <run_b> <setup_desc>"""
import sys, os, shutil
E2, T, sid, a, b, desc = sys.argv[1:7]
OLD = "The code is a copy of a small Python library in {{TARGET_DIR}}. You may read any file there, and you may run its tests or small scripts with {{PYTHON}} (pytest is installed)."
NEW = f"The code is a copy of {desc} in {{{{TARGET_DIR}}}}. You may read any file there. Do not run any code."
R = f'{E2}/{T}/runs'; d = f'{R}/{sid}'
assert not os.path.exists(d), d
for x in (a, b): assert os.path.exists(f'{R}/{x}/review.json'), x
shutil.copytree(f'{E2}/{T}/snapshot', f'{d}/code')
shutil.copy(f'{R}/{a}/review.json', f'{d}/review-a.json'); shutil.copy(f'{R}/{b}/review.json', f'{d}/review-b.json')
t = open(f'{E2}/prompts/synthesis.md').read(); assert t.count(OLD) == 1
t = t.replace(OLD, NEW).replace('path/to/file.py:42', 'path/to/file:42')
p = (t.replace('{{TARGET_DIR}}', f'{d}/code').replace('{{OUTPUT_FILE}}', f'{d}/review.json')
     .replace('{{REVIEW_A}}', f'{d}/review-a.json').replace('{{REVIEW_B}}', f'{d}/review-b.json'))
assert '{{' not in p
open(f'{d}/instructions.md', 'w').write(p); open(f'{d}/inputs.txt', 'w').write(f'A={a}\nB={b}\n')
print(sid, 'ok')
