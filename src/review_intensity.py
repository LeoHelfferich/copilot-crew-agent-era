import json, glob, collections
agg = collections.defaultdict(lambda: [0, 0, set()])
files = glob.glob('data/raw/rev2024/*.json')
for f in files:
    for r, (m, rv, who) in json.load(open(f)).items():
        a = agg[r]; a[0] += m; a[1] += rv; a[2].update(who)
json.dump({r: {'merged': a[0], 'reviews': a[1], 'reviewers': len(a[2])} for r, a in agg.items()},
          open('data/derived/review_intensity.json', 'w'))
print(len(files), 'hours', len(agg), 'repos')
