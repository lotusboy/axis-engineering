"""Flag tool calls that touch paths outside the run folder. Usage: iso_check.py <tasks_dir> <runs_dir> <agents.tsv>"""
import json, sys, re, os
# PRIVATE: a regex naming the folders a run must never touch (the earlier review outputs, the
# owner's notes and the source repositories). The patterns used are private and not published.
PRIVATE = r'<private-folder-patterns>'
tasks, runs, tsv = sys.argv[1:4]
for line in open(tsv).read().split('\n')[1:]:
    if not line.strip(): continue
    run, aid = line.split('\t')[:2]
    f = f'{tasks}/{aid}.output'
    if not os.path.exists(f): print(run, 'NO TRANSCRIPT'); continue
    own = f'{runs}/{run}'; flags = []; n = 0
    for l in open(f):
        try: o = json.loads(l)
        except Exception: continue
        m = o.get('message', {})
        if not isinstance(m, dict) or not isinstance(m.get('content'), list): continue
        for c in m['content']:
            if c.get('type') != 'tool_use': continue
            n += 1
            s = json.dumps(c.get('input', {})).replace(own, '<RUN>')
            s = re.sub(r'/[^"\s]*/\.claude/projects/[^"\s]*/tool-results/[^"\s]*', '<TOOLRESULT>', s)
            for p in re.findall(r'(/(?:Users|private|tmp|var|etc|opt|home)[^\s"\'\\]*)', s):
                if True:
                    flags.append(f"{c.get('name')}:{p[:120]}")
            if re.search(PRIVATE + r'|\.\./', s): flags.append(f"{c.get('name')}:PATTERN {s[:160]}")
    print(run, 'tool_calls', n, 'flags', len(flags), sorted(set(flags))[:5])
