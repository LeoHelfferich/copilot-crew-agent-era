"""Discovery-free random-sample arm: treated and controls are random frame repos (selected on 2024 activity only).
Usage: BOOT=999 python src/random_arm.py results/random_arm.json"""
import json, os, sys, collections
import numpy as np
sys.path.insert(0, 'src')
import estimate as E
S = json.load(open('data/derived/sample.json'))
FORKS = set(json.load(open('data/derived/forks.json')))
units = [u for u in S['units'] if u['arm'] in ('frame_trailer', 'later_frame_trailer', 'later_frame_botpr', 'never')
         and u['repo'] not in FORKS]
P = E.load(units, ['data/derived/panels_ctrl'])
units = [u for u in units if u['repo'] in P]
trt = [u for u in units if u['arm'] == 'frame_trailer']
nyt = [u for u in units if u['arm'] != 'never']
nev = [u for u in units if u['arm'] == 'never']
gi = lambda u: E.MI[u['g']] if u.get('g') in E.MI else E.NEVER
def mat(us, kind='prs_human', who=None):
    return np.array([E.series(P[u['repo']], kind, who(u) if who else None) for u in us])
def run(t, c, label, post, kind='prs_human', who=None):
    d = E.DiD(mat(t, kind, who), [gi(u) for u in t], mat(c), [gi(u) for u in c])
    r = d.summary(post=post); r.pop('_boot_post', None); r['label'] = label
    print(f"{label:45s} nT={r['n_treated']} nC={r['n_control']} {r['post_pct']:+.1f}% [{r['post_pct_ci'][0]:+.1f},{r['post_pct_ci'][1]:+.1f}] "
          f"placebo {r['placebo_pct']:+.1f}% [{r['placebo_pct_ci'][0]:+.1f},{r['placebo_pct_ci'][1]:+.1f}]", flush=True)
    return r
ad = {u['repo']: E.adopter(P[u['repo']]) for u in trt}
ta = [u for u in trt if ad[u['repo']]]
R = {'n': {'treated': len(trt), 'nyt_controls': len(nyt), 'never': len(nev)},
     'cohorts': dict(collections.Counter(u['g'] for u in trt))}
R['fair_e0_5'] = run(trt, nyt, 'random arm NYT e0..5', range(0, 6))
R['fair_e1_5'] = run(trt, nyt, 'random arm NYT e1..5', range(1, 6))
R['fair_e0_11'] = run(trt, nyt, 'random arm NYT e0..11', range(0, 12))
R['teammates_e1_5'] = run(ta, nyt, 'random arm teammates e1..5', range(1, 6), 'minus_who', lambda u: ad[u['repo']])
R['teammates_e1_11'] = run(ta, nyt, 'random arm teammates e1..11', range(1, 12), 'minus_who', lambda u: ad[u['repo']])
R['naive_never_e0_12'] = run(trt, nev, 'random arm vs never-marked e0..12', range(0, 13))
gc = np.array([gi(u) for u in nyt])
R['mean_nyt_controls_by_e'] = {e: int(np.mean([np.sum(gc > gi(u) + e) for u in trt])) for e in range(12)}
print(R['n'], R['mean_nyt_controls_by_e'])
json.dump(R, open(sys.argv[1], 'w'), indent=1, default=float)
