"""Blind the 18 condition outputs for grading.
Usage: python3 blind.py <EXP> [runs_dir grading_dir map_file seed]  (defaults: runs grading key/blind-map.json 20261204)"""
import sys, json, re, random, os
E = sys.argv[1]
RD, GD, MAP, SEED = (sys.argv[2:6] if len(sys.argv) > 2 else ["runs", "grading", "key/blind-map.json", "20261204"])
SETS = {'C0': ['c0-r1','c0-r2','c0-r3'], 'P1': ['p1-r1','p1-r2','p1-r3'], 'H1': ['h1-r1','h1-r2','h1-r3'],
        'H1x2': ['syn-h1x2-r1','syn-h1x2-r2','syn-h1x2-r3'], 'H2': ['syn-h2-r1','syn-h2-r2','syn-h2-r3'],
        'P2': ['syn-p2-r1','syn-p2-r2','syn-p2-r3']}
HANDLES = "Genba;Seven Factors of Awakening;Seven Factors;Kaizen;Shoshin;First Principles;Wabi-sabi;Wu Wei;MECE;Pyramid Principle;BLUF;Five Whys;Eisenhower Matrix;Gang of Four;Fowler's Catalog;SOLID;DDD;Feathers' Legacy Code;Kent Beck's Four Rules;Hexagonal Architecture;12-Factor App;Cognitive Load Theory;Google SRE;Red Team;Pre-mortem;Premortem;STRIDE;Chaos Engineering;Muda;Andon;Devil's Advocate;Cynefin;Poka-yoke;Pokayoke;Jidoka;YAGNI;Occam's Razor;Theory of Constraints;Chesterton's Fence;Two-Pass;Axis;Review A;Review B;Pass 1;Pass 2".split(';')
pat = re.compile(r'(?<![A-Za-z])(' + '|'.join(re.escape(h) for h in sorted(HANDLES, key=len, reverse=True)) + r')(?![A-Za-z])', re.I)
KEEP = ['severity', 'title', 'locations', 'description', 'evidence']
runs = [(c, r) for c, rs in SETS.items() for r in rs]
rng = random.Random(int(SEED))
ids = [f'G{i:02d}' for i in range(1, len(runs) + 1)]
rng.shuffle(ids)
os.makedirs(f'{E}/{GD}/blind', exist_ok=True)
mapping, hits = {}, 0
for (cond, run), gid in zip(runs, ids):
    d = json.load(open(f'{E}/{RD}/{run}/review.json'))
    out = []
    for i, f in enumerate(d['findings'], 1):
        g = {'id': f'F{i}'}
        for k in KEEP:
            v = f.get(k, '' if k != 'locations' else [])
            if isinstance(v, str):
                v, n = pat.subn('[term]', v); hits += n
            elif isinstance(v, list):
                v = [pat.sub('[term]', x) if isinstance(x, str) else x for x in v]
            g[k] = v
        out.append(g)
    json.dump({'findings': out}, open(f'{E}/{GD}/blind/{gid}.json', 'w'), indent=2)
    mapping[gid] = {'condition': cond, 'run': run, 'n_findings': len(out)}
json.dump(dict(sorted(mapping.items())), open(f'{E}/{MAP}', 'w'), indent=2)
print(f'{len(runs)} outputs blinded; {hits} handle/label mentions replaced')
