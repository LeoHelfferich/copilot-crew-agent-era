import json, glob, collections, sys
src = sys.argv[1]
rep = collections.defaultdict(lambda: {'m': collections.Counter(), 'hours': set()})
for f in glob.glob(f'{src}/*.jsonl'):
    for l in open(f):
        x = json.loads(l)
        if x['kind'] in ('commit', 'botpr'):
            r = rep[x['repo']]; r['m'][x['m']] += 1; r['hours'].add(x['h']); r['rid'] = x['rid']
print(len(rep), file=sys.stderr)
print(collections.Counter(k for r in rep.values() for k in r['m']), file=sys.stderr)
for name, r in sorted(rep.items()):
    print(json.dumps({'repo': name, 'rid': r['rid'], 'markers': dict(r['m']), 'n_hours': len(r['hours'])}))
