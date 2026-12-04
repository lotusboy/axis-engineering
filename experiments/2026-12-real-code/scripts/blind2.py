"""Blind the 12 experiment-2 results for one target. Usage: python3 blind2.py <TARGET_DIR> <seed>
Reads <TARGET_DIR>/runs, writes <TARGET_DIR>/grading/blind and <TARGET_DIR>/grading/blind-map.json."""
import sys, json, re, random, os
E, SEED = sys.argv[1], sys.argv[2]
RD, GD, MAP = "runs", "grading", "grading/blind-map.json"
SETS = {'C0': ['c0-r1','c0-r2','c0-r3'], 'C0x2': ['c0x2-r1','c0x2-r2','c0x2-r3'],
        'H1': ['h1-r1','h1-r2','h1-r3'], 'H2': ['h2-r1','h2-r2','h2-r3']}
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
