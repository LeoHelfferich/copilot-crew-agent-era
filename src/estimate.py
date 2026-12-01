"""CS-style group-time DiD in ratio (Poisson-like) form with repo-cluster bootstrap.

Usage: python src/estimate.py  -> results/*.json, figures/*.png
"""
import json, os, sys, collections, math
import numpy as np
sys.path.insert(0, 'src')
from sample import madd, months, HUMAN_CH

M0, M1 = '2023-06', '2026-10'
MONTHS = months(M0, M1)
MI = {m: i for i, m in enumerate(MONTHS)}
NEVER = 10 ** 6
EV = list(range(-12, 13))
B = int(os.environ.get('BOOT', 999))
rng = np.random.default_rng(20261123)

def load(units, pdirs):
    P = {}
    for u in units:
        for pd in pdirs:
            f = os.path.join(pd, u['repo'].replace('/', '__') + '.json')
            if os.path.exists(f):
                P[u['repo']] = json.load(open(f)); break
    return P

def adopter(d):
    best = None
    for k in HUMAN_CH:
        x = d['first'].get(k)
        if x and (best is None or x['month'] < best[0]):
            best = (x['month'], x['author'])
    if best and best[1]:
        return best[1]
    people = sorted(p for k in HUMAN_CH for p in d.get('trailer_people', {}).get(k, []))
    return people[0][1] if people else None

def series(d, kind, who=None, g=None):
    y = np.zeros(len(MONTHS))
    for m, p in d['panel'].items():
        if m not in MI:
            continue
        if kind == 'prs_human':
            v = p['prs_human']
        elif kind == 'prs':
            v = p['prs']
        elif kind == 'humans':
            v = p['humans']
        elif kind == 'reverts':
            v = p['reverts']
        elif kind == 'minus_who':
            v = p['prs_human'] - p['pr_by'].get(who, 0) if who else p['prs_human']
        elif kind == 'only_who':
            v = p['pr_by'].get(who, 0) if who else 0
        y[MI[m]] = v
    return y

def top_author(d, g):
    c = collections.Counter()
    for k in range(1, 13):
        for a, n in d['panel'].get(madd(g, -k), {}).get('pr_by', {}).items():
            c[a] += n
    return c

class DiD:
    """Treated units (with cohort g) vs control units (never or later cohort)."""
    def __init__(self, Yt, gt, Yc, gc, ev=EV, base=(-6, -1)):
        self.Yt, self.gt, self.Yc, self.gc = Yt, np.array(gt), Yc, np.array(gc)
        self.ev, self.base = ev, base
        self.cohorts = sorted(set(gt))

    def _prep(self):
        if hasattr(self, '_cache'):
            return
        self._cache = {}
        L = self.base[1] - self.base[0] + 1
        for g in self.cohorts:
            gi = int(g)  # cohorts are month indices
            if gi + self.base[0] < 0:
                continue
            tmask = (self.gt == gi).astype(float)
            bt = self.Yt[:, gi + self.base[0]: gi + self.base[1] + 1].sum(1) / L
            bc = self.Yc[:, gi + self.base[0]: gi + self.base[1] + 1].sum(1) / L
            self._cache[g] = (gi, tmask, bt, bc)

    def att(self, wt=None, wc=None):
        """Returns dict e -> log-ratio aggregated over cohorts (weights = weighted cohort size)."""
        self._prep()
        wt = np.ones(len(self.gt)) if wt is None else wt
        wc = np.ones(len(self.gc)) if wc is None else wc
        out = {}
        for e in self.ev:
            num, den = 0.0, 0.0
            for g, (gi, tmask, btv, bcv) in self._cache.items():
                if gi + e >= len(MONTHS) or gi + e < 0:
                    continue
                tm = tmask * wt
                n = tm.sum()
                if n == 0:
                    continue
                cm = (self.gc > gi + max(e, self.base[1])) * wc
                if cm.sum() == 0:
                    continue
                bt, bc = tm @ btv, cm @ bcv
                yt, yc = tm @ self.Yt[:, gi + e], cm @ self.Yc[:, gi + e]
                if bt <= 0 or bc <= 0 or yt <= 0 or yc <= 0:
                    continue
                num += n * math.log((yt / bt) / (yc / bc)); den += n
            out[e] = num / den if den else float('nan')
        return out

    def summary(self, post=range(0, 13), placebo=range(-12, -6)):
        pt = self.att()
        ests = {'event': pt, 'post': np.nanmean([pt[e] for e in post]), 'placebo': np.nanmean([pt[e] for e in placebo])}
        boots = {'post': [], 'placebo': [], 'event': collections.defaultdict(list)}
        nt, nc = len(self.gt), len(self.gc)
        for _ in range(B):
            wt = rng.multinomial(nt, np.ones(nt) / nt).astype(float)
            wc = rng.multinomial(nc, np.ones(nc) / nc).astype(float)
            a = self.att(wt, wc)
            boots['post'].append(np.nanmean([a[e] for e in post]))
            boots['placebo'].append(np.nanmean([a[e] for e in placebo]))
            for e in self.ev:
                boots['event'][e].append(a[e])
        ci = lambda v: [float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))]
        pval = lambda v, est: float(min(1.0, 2 * min(np.mean(np.array(v) - est + 0 <= -est), np.mean(np.array(v) - est >= -est)))) if False else None
        res = {'n_treated': int(nt), 'n_control': int(nc),
               'post_logratio': float(ests['post']), 'post_ci': ci(boots['post']),
               'post_pct': 100 * (math.exp(ests['post']) - 1),
               'post_pct_ci': [100 * (math.exp(x) - 1) for x in ci(boots['post'])],
               'placebo_pct': 100 * (math.exp(ests['placebo']) - 1),
               'placebo_pct_ci': [100 * (math.exp(x) - 1) for x in ci(boots['placebo'])],
               'p_two_sided': float(2 * min(np.mean(np.array(boots['post']) <= 0), np.mean(np.array(boots['post']) >= 0))),
               'event': {str(e): [100 * (math.exp(pt[e]) - 1) if not math.isnan(pt[e]) else None] +
                         [100 * (math.exp(x) - 1) for x in ci(boots['event'][e])] for e in self.ev}}
        res['_boot_post'] = boots['post']
        return res
