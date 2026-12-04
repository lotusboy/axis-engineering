"""Per-result and per-condition measures for one target. Usage: analyse2.py <TARGET_DIR> [verdicts.json]"""
import json, glob, sys, collections, os
T = sys.argv[1]; G = f'{T}/grading'
cat = json.load(open(f'{G}/catalogue/catalogue.json'))['issues']
if len(sys.argv) > 2: V = {v['id']: v for v in json.load(open(sys.argv[2]))['verdicts']}
else: V = {v['id']: v for k in (1, 2, 3) for v in json.load(open(f'{G}/verdict-b{k}/verdicts.json'))['verdicts']}
assert set(V) == {i['id'] for i in cat}, set(V) ^ {i['id'] for i in cat}
bmap = json.load(open(f'{G}/blind-map.json'))
use = {}
for l in open(f'{T}/usage.tsv').read().split('\n')[1:]:
    if l.strip(): r, tok = l.split('\t')[:2]; use[r] = int(tok)
prim, also = collections.defaultdict(set), collections.defaultdict(set)
nf = collections.Counter()
fiss = collections.defaultdict(list)
for i in cat:
    for m in i['members']:
        g = m.split(':')[0]; prim[g].add(i['id']); fiss[g].append(i['id'])
    for m, ids in (i.get('also') or {}).items():
        also[m.split(':')[0]].update(ids)
def tokens(run):
    t = use[run]
    for l in (open(f'{T}/runs/{run}/inputs.txt').read().split() if os.path.exists(f'{T}/runs/{run}/inputs.txt') else []):
        t += use[l.split('=')[1]]
    return t
rows = []
for g, m in sorted(bmap.items()):
    P = prim[g]; L = P | also[g]
    real = {i for i in P if V[i]['verdict'] == 'real'}
    realL = {i for i in L if V[i]['verdict'] == 'real'}
    hi = {i for i in real if V[i]['severity'] in ('P0', 'P1')}
    fr = sum(1 for i in fiss[g] if V[i]['verdict'] == 'real')
    fn = sum(1 for i in fiss[g] if V[i]['verdict'] == 'not_real')
    fu = sum(1 for i in fiss[g] if V[i]['verdict'] == 'unsure')
    rows.append(dict(cond=m['condition'], run=m['run'], g=g, findings=len(fiss[g]), real=len(real), real_lenient=len(realL),
                     real_p0p1=len(hi), notreal_findings=fn, unsure_findings=fu,
                     precision=round(fr / (fr + fn), 2) if fr + fn else None, tokens=tokens(m['run'])))
order = ['C0', 'C0x2', 'H1', 'H2']
print('cond run g findings real real_lenient real_p0p1 notreal unsure precision tokens')
for c in order:
    for r in sorted((r for r in rows if r['cond'] == c), key=lambda r: r['run']):
        print(c, r['run'], r['g'], r['findings'], r['real'], r['real_lenient'], r['real_p0p1'], r['notreal_findings'], r['unsure_findings'], r['precision'], r['tokens'])
print('\nranges (min-max over 3 runs)')
for k in ['real', 'real_lenient', 'real_p0p1', 'notreal_findings', 'precision', 'tokens']:
    print(k, {c: (min(r[k] for r in rows if r['cond'] == c), max(r[k] for r in rows if r['cond'] == c)) for c in order})
vc = collections.Counter(v['verdict'] for v in V.values()); print('\nissue verdicts', dict(vc))
print('real issues found by any result:', len({i for g in prim for i in prim[g] if V[i]['verdict']=='real'}))
json.dump(rows, open(f'{G}/results.json', 'w'), indent=1)
