"""Recompute every number in the README from the published files.

Usage (from this folder):
    python3 scripts/analyse.py              # Opus 5.5, high effort
    python3 scripts/analyse.py sonnet-low   # Sonnet 5.5, low effort

"Planted found" is strict: one finding counts for at most one planted defect.
"Lenient" also credits a second planted defect that the grader's note says the
same finding covers (for example one finding naming both SQL injections).
"""
import collections
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONDITIONS = ['C0', 'P1', 'H1', 'H1x2', 'H2', 'P2']
SEVERE = {'D01', 'D02', 'D03', 'D04'}  # security + data loss
RUNS_IN = {  # agent runs that make up one result of each condition (n = 1..3)
    'C0': lambda n: [f'c0-r{n}'],
    'P1': lambda n: [f'p1-r{n}'],
    'H1': lambda n: [f'h1-r{n}'],
    'H1x2': lambda n: [f'h1-r{n}', f'h1-r{n + 3}', f'syn-h1x2-r{n}'],
    'H2': lambda n: [f'h1-r{n}', f'h2p2-r{n}', f'syn-h2-r{n}'],
    'P2': lambda n: [f'p1-r{n}', f'p2p2-r{n}', f'syn-p2-r{n}'],
}


def load(path):
    with open(os.path.join(HERE, path)) as f:
        return json.load(f)


SETS = {
    'opus-high': ('key/blind-map.json', 'grading', 'outputs'),
    'sonnet-low': ('key/blind-map-sonnet-low.json', 'grading-sonnet-low', 'outputs-sonnet-low'),
}


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else 'opus-high'
    map_file, gdir, odir = SETS[name]
    blind_map = load(map_file)
    issues = load(f'{gdir}/unplanted-normalised.json')['issues']
    verdict = {ref: (i['issue'], i['verdict']) for i in issues for ref in i['refs']}
    with open(os.path.join(HERE, f'{odir}/usage.tsv')) as f:
        usage = {r['run']: r for r in csv.DictReader(f, delimiter='\t')}

    per = collections.defaultdict(list)
    for gid, info in blind_map.items():
        grades = load(f'{gdir}/grades/{gid}.json')['grades']
        planted = {g['match'] for g in grades if g['match']}
        lenient = set(planted)
        for g in grades:
            if g['match']:
                lenient |= set(re.findall(r'D\d\d', g.get('note', '')))
        artefact = real_findings = not_real = 0
        real_issues = set()
        for g in grades:
            if g['match']:
                continue
            issue, v = verdict[f"{gid}/{g['id']}"]
            if v == 'excluded':
                artefact += 1
            elif v == 'real':
                real_findings += 1
                real_issues.add(issue)
            else:
                not_real += 1
        matched = sum(1 for g in grades if g['match'])
        n = int(info['run'].rsplit('-r', 1)[1])
        runs = RUNS_IN[info['condition']](n)
        per[info['condition']].append({
            'run': info['run'],
            'recall': len(planted),
            'lenient': len(lenient),
            'missed': sorted({f'D{i:02d}' for i in range(1, 13)} - planted),
            'severe': len(planted & SEVERE),
            'real_issues': len(real_issues),
            'not_real': not_real,
            'precision': (matched + real_findings) / (len(grades) - artefact),
            'citations': sum(g['citation_ok'] for g in grades) / len(grades),
            'findings': len(grades),
            'tokens': sum(int(usage[r]['tokens']) for r in runs),
        })

    def rng(rows, key, fmt='{:.0f}'):
        vals = [r[key] for r in rows]
        lo, hi = fmt.format(min(vals)), fmt.format(max(vals))
        return lo if lo == hi else f'{lo}–{hi}'

    print(f'Set: {name}')
    print('| Condition | Planted found (of 12) | Lenient | Security + data loss (of 4) | Real unplanted issues '
          '| Not-real findings | Precision | Citations correct | Findings | Tokens (mean) |')
    print('|---|---|---|---|---|---|---|---|---|---|')
    for c in CONDITIONS:
        rows = per[c]
        mean_tok = sum(r['tokens'] for r in rows) / len(rows) / 1000
        print(f"| {c} | {rng(rows, 'recall')} | {rng(rows, 'lenient')} | {rng(rows, 'severe')} | {rng(rows, 'real_issues')} "
              f"| {rng(rows, 'not_real')} | {rng(rows, 'precision', '{:.2f}')} "
              f"| {rng(rows, 'citations', '{:.2f}')} | {rng(rows, 'findings')} | {mean_tok:.0f}k |")
    print()
    for c in CONDITIONS:
        for r in sorted(per[c], key=lambda r: r['run']):
            print(f"{c:5} {r['run']:12} recall {r['recall']}/12 missed {','.join(r['missed'])} "
                  f"real-unplanted {r['real_issues']}")


if __name__ == '__main__':
    main()
