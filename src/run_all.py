"""Run every pre-registered analysis. Writes results/results.json and figures."""
import json, os, sys, math, collections
import numpy as np
sys.path.insert(0, 'src')
import estimate as E
from sample import madd
from frame import load_frame

S = json.load(open('data/derived/sample.json'))
FRAME, NFH = load_frame()
units = [u for u in S['units'] if u['repo'] in FRAME] if os.environ.get('FRAME', '1') == '1' else S['units']
P = E.load(units, ['data/derived/panels', 'data/derived/panels_ctrl'])
units = [u for u in units if u['repo'] in P]
RD = json.load(open('data/derived/review_density.json')) if os.path.exists('data/derived/review_density.json') else {}
FORKS = set(json.load(open('data/derived/forks.json'))) if os.path.exists('data/derived/forks.json') else set()
units = [u for u in units if u['repo'] not in FORKS]

def gidx(u):
    return E.MI[u['g']] if u.get('g') and u['g'] in E.MI else E.NEVER

trt = [u for u in units if u['arm'] == 'trailer']
bot = [u for u in units if u['arm'] == 'botpr']
nev = [u for u in units if u['arm'] == 'never']
later = [u for u in units if u['arm'].startswith('later_')]
ftrt = [u for u in units if u['arm'] == 'frame_trailer']   # discovery-free treated (random frame sample)

def ctrl_set(kind):
    if kind == 'all':
        return nev + later + trt + ftrt   # treated units act as not-yet-treated controls before their g
    if kind == 'nyt':
        if os.environ.get('NYT_POOL') == 'discovered':   # pre-registered R1 pool: discovered units only
            return [u for u in later if 'frame' not in u['arm']] + trt
        return later + trt + ftrt
    if kind == 'never':
        return nev

def mat(us, kind='prs_human', who=None):
    return np.array([E.series(P[u['repo']], kind, who(u) if who else None) for u in us])

def run(tunits, cunits, kind='prs_human', ckind=None, ev=E.EV, post=range(0, 13), tw=None, cw=None, label=''):
    Yt = mat(tunits, kind[0] if isinstance(kind, tuple) else kind, kind[1] if isinstance(kind, tuple) else None)
    ck = ckind or (kind if not isinstance(kind, tuple) else 'prs_human')
    Yc = mat(cunits, ck[0] if isinstance(ck, tuple) else ck, ck[1] if isinstance(ck, tuple) else None)
    d = E.DiD(Yt, [gidx(u) for u in tunits], Yc, [gidx(u) for u in cunits], ev=ev)
    r = d.summary(post=post)
    r['label'] = label
    print(f"{label:55s} nT={r['n_treated']:4d} nC={r['n_control']:4d} post={r['post_pct']:+6.1f}% "
          f"[{r['post_pct_ci'][0]:+6.1f},{r['post_pct_ci'][1]:+6.1f}] p={r['p_two_sided']:.3f} "
          f"placebo={r['placebo_pct']:+5.1f}% [{r['placebo_pct_ci'][0]:+5.1f},{r['placebo_pct_ci'][1]:+5.1f}]", flush=True)
    return r

R = {'funnel': S['funnel'], 'frame_hours': NFH,
     'n': {'trailer': len(trt), 'botpr': len(bot), 'never': len(nev), 'later': len(later)}}
print(R['n'])
C_all = ctrl_set('all')
R['H1'] = run(trt, C_all, label='H1 human PRs, all controls')
R['H1_Y1'] = run(trt, C_all, kind='prs', label='R5 all PRs incl bots')
R['R1_nyt'] = run(trt, ctrl_set('nyt'), post=range(0, 6), label='R1 not-yet-treated only, e0..5')
R['R2_never'] = run(trt, ctrl_set('never'), label='R2 never-marked only')
R['humans'] = run(trt, C_all, kind='humans', label='Active humans / month')
R['reverts'] = run(trt, C_all, kind='reverts', label='Reverts (exploratory)')

# R3 equal weight per repo: normalise each repo by its own base (B over g-6..g-1 or 2025-02 window for never)
def norm_units(us):
    out = []
    for u in us:
        g = u['g'] if u.get('g') and u['g'] in E.MI else None
        y = E.series(P[u['repo']], 'prs_human')
        gi = E.MI[g] if g and E.MI[g] >= 6 else E.MI['2025-02']
        b = y[gi - 6:gi].mean()
        out.append(y / b if b > 0 else y * 0)
    return np.array(out)
d = E.DiD(norm_units(trt), [gidx(u) for u in trt], norm_units(C_all), [gidx(u) for u in C_all])
r3 = d.summary(); r3['label'] = 'R3 equal-weight'; R['R3_equal'] = r3
print('R3 equal weight', round(r3['post_pct'], 1), [round(x, 1) for x in r3['post_pct_ci']])

# H3 decomposition: adopter vs teammates
ad = {u['repo']: E.adopter(P[u['repo']]) for u in trt}
trt_ad = [u for u in trt if ad[u['repo']]]
R['H3_teammates'] = run(trt_ad, C_all, kind=('minus_who', lambda u: ad[u['repo']]), ckind='prs_human',
                        post=range(1, 13), label='H3 teammates (team minus adopter) vs full controls')
def top1(u):
    g = u['g'] if u.get('g') else '2025-02'
    c = E.top_author(P[u['repo']], g)
    return c.most_common(1)[0][0] if c else None
R['H3_teammates_vs_ctrl_minus_top'] = run(trt_ad, C_all, kind=('minus_who', lambda u: ad[u['repo']]),
                        ckind=('minus_who', top1), post=range(1, 13), label='H3 teammates vs controls minus top author')
R['H3_adopter'] = run(trt_ad, C_all, kind=('only_who', lambda u: ad[u['repo']]), ckind=('only_who', top1),
                      post=range(1, 13), label='H3 adopter own PRs vs control top author')

# H2 review intensity moderator (GH Archive 2024 sampled hours: non-author reviews per merged PR), median split
def h2(dens, tag, minmerged=0):
    if len(dens) < 20:
        return
    med = float(np.median(list(dens.values())))
    lo = [u for u in trt if u['repo'] in dens and dens[u['repo']] <= med]
    hi = [u for u in trt if u['repo'] in dens and dens[u['repo']] > med]
    R[tag + '_median'] = med
    R[tag + '_low'] = run(lo, C_all, label=f'{tag} low review (<= {med:.2f})')
    R[tag + '_high'] = run(hi, C_all, label=f'{tag} high review (> {med:.2f})')
    diff = np.array(R[tag + '_high']['_boot_post']) - np.array(R[tag + '_low']['_boot_post'])
    R[tag + '_diff'] = {'logratio': R[tag + '_high']['post_logratio'] - R[tag + '_low']['post_logratio'],
                        'ci': [float(np.percentile(diff, 2.5)), float(np.percentile(diff, 97.5))]}
    print(tag, 'diff high-low (log)', R[tag + '_diff'], flush=True)
REV = {}
if os.path.exists('data/derived/review_intensity.json'):
    REV = json.load(open('data/derived/review_intensity.json'))
dens_ga = {u['repo']: REV[u['repo']]['reviews'] / REV[u['repo']]['merged'] for u in trt
           if u['repo'] in REV and REV[u['repo']]['merged'] >= 5}
h2(dens_ga, 'H2')
dens_s = {}
for u in trt:
    x = RD.get(u['repo'])
    if x and x.get('merged'):
        dens_s[u['repo']] = x['approved'] / x['merged']
h2(dens_s, 'H2s_search')
both = [r for r in dens_s if r in dens_ga]
if len(both) >= 10:
    from scipy.stats import spearmanr
    R['H2_validation_spearman'] = {'n': len(both), 'rho': float(spearmanr([dens_s[r] for r in both], [dens_ga[r] for r in both])[0])}
    print('validation', R['H2_validation_spearman'])
# secondary moderator: merged-by-other share on merge-commit repos
mbo = {}
for u in trt:
    pre = [madd(u['g'], -k) for k in range(1, 13)]
    pp = P[u['repo']]['panel']
    mc = sum(pp.get(m, {}).get('merge_commits', 0) for m in pre)
    if mc >= 12:
        mbo[u['repo']] = sum(pp.get(m, {}).get('merged_by_other', 0) for m in pre) / mc
if len(mbo) >= 20:
    med2 = float(np.median(list(mbo.values())))
    R['H2b_low'] = run([u for u in trt if mbo.get(u['repo'], 9) <= med2], C_all, label=f'H2b merged-by-other low (<= {med2:.2f})')
    R['H2b_high'] = run([u for u in trt if u['repo'] in mbo and mbo[u['repo']] > med2], C_all, label='H2b merged-by-other high')

# H4 adopter role: core vs peripheral
role = {}
for u in trt_ad:
    c = E.top_author(P[u['repo']], u['g']); tot = sum(c.values())
    a = ad[u['repo']]
    top2 = [x for x, _ in c.most_common(2)]
    role[u['repo']] = 'core' if (a in top2 or (tot and c.get(a, 0) / tot >= 0.25)) else 'peripheral'
R['H4_n'] = dict(collections.Counter(role.values()))
R['H4_core'] = run([u for u in trt_ad if role[u['repo']] == 'core'], C_all, label='H4 core adopter')
R['H4_peripheral'] = run([u for u in trt_ad if role[u['repo']] == 'peripheral'], C_all, label='H4 peripheral adopter')
diff = np.array(R['H4_core']['_boot_post']) - np.array(R['H4_peripheral']['_boot_post'])
R['H4_diff'] = {'logratio': R['H4_core']['post_logratio'] - R['H4_peripheral']['post_logratio'],
                'ci': [float(np.percentile(diff, 2.5)), float(np.percentile(diff, 97.5))]}
print('H4 diff core-peripheral (log)', R['H4_diff'])
# diffusion: months until a second human uses a trailer
def second(u):
    d = P[u['repo']]; ppl = collections.defaultdict(lambda: '9999')
    for k, lst in d.get('trailer_people', {}).items():
        if k in ('claude', 'cursor', 'codex', 'aider', 'copilot_trailer'):
            for m, w in lst:
                ppl[w] = min(ppl[w], m)
    ms = sorted(ppl.values())
    if len(ms) < 2 or ms[1] > '2026-10':
        return None
    a, b = ms[0], ms[1]
    return (int(b[:4]) * 12 + int(b[5:7])) - (int(a[:4]) * 12 + int(a[5:7]))
diffu = collections.defaultdict(list)
for u in trt_ad:
    s = second(u)
    diffu[role[u['repo']]].append(s)
R['H4_diffusion'] = {k: {'n': len(v), 'share_second_within_6m': float(np.mean([x is not None and x <= 6 for x in v])),
                          'share_second_ever': float(np.mean([x is not None for x in v])),
                          'median_months_if_any': float(np.median([x for x in v if x is not None])) if any(x is not None for x in v) else None}
                     for k, v in diffu.items()}
print('diffusion', R['H4_diffusion'])

# bot arm (secondary)
if len(bot) >= 20:
    R['BOT'] = run(bot, nev + later, label='Bot-PR arm (never+later controls)')

# cohort sizes and channel mix
R['cohorts'] = dict(collections.Counter(u['g'] for u in trt))
ch = collections.Counter()
for u in trt:
    f = P[u['repo']]['first']; best = min((f[k]['month'], k) for k in ('claude', 'cursor', 'codex', 'aider', 'copilot_trailer') if k in f)
    ch[best[1]] += 1
R['first_channel'] = dict(ch)
for k in list(R):
    if isinstance(R[k], dict):
        R[k].pop('_boot_post', None)
os.makedirs('results', exist_ok=True)
json.dump(R, open(os.environ.get('OUT', 'results/results.json'), 'w'), indent=1, default=float)

# ---- Added after preliminary look (logged in CHANGELOG): never-marked controls show a strong pre-trend,
# so every key contrast is also reported with not-yet-treated controls only, e = 0..5 (pre-registered R1 window).
NYT = ctrl_set('nyt')
R['nyt'] = {}
R['nyt']['H1'] = run(trt, NYT, post=range(0, 6), label='NYT H1 human PRs e0..5')
R['nyt']['H1_e1_5'] = run(trt, NYT, post=range(1, 6), label='NYT H1 human PRs e1..5 (no adoption month)')
R['nyt']['Y1'] = run(trt, NYT, kind='prs', post=range(0, 6), label='NYT all PRs e0..5')
R['nyt']['humans'] = run(trt, NYT, kind='humans', post=range(0, 6), label='NYT active humans e0..5')
R['nyt']['reverts'] = run(trt, NYT, kind='reverts', post=range(0, 6), label='NYT reverts e0..5')
R['nyt']['H3_team'] = run(trt_ad, NYT, kind=('minus_who', lambda u: ad[u['repo']]), ckind=('minus_who', top1),
                          post=range(1, 6), label='NYT H3 teammates vs ctrl minus top author e1..5')
R['nyt']['H3_team_full'] = run(trt_ad, NYT, kind=('minus_who', lambda u: ad[u['repo']]), ckind='prs_human',
                          post=range(1, 6), label='NYT H3 teammates vs full ctrl e1..5')
R['nyt']['H3_adopter'] = run(trt_ad, NYT, kind=('only_who', lambda u: ad[u['repo']]), ckind=('only_who', top1),
                             post=range(1, 6), label='NYT H3 adopter vs ctrl top author e1..5')
def split(dens, tag):
    if len(dens) < 20:
        return
    med = float(np.median(list(dens.values())))
    lo = [u for u in trt if u['repo'] in dens and dens[u['repo']] <= med]
    hi = [u for u in trt if u['repo'] in dens and dens[u['repo']] > med]
    a = run(lo, NYT, post=range(0, 6), label=f'NYT {tag} low (<= {med:.2f})')
    b = run(hi, NYT, post=range(0, 6), label=f'NYT {tag} high (> {med:.2f})')
    d = np.array(b['_boot_post']) - np.array(a['_boot_post'])
    R['nyt'][tag] = {'median': med, 'low': a, 'high': b, 'diff_logratio': b['post_logratio'] - a['post_logratio'],
                     'diff_ci': [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]}
    print('NYT', tag, 'diff', R['nyt'][tag]['diff_logratio'], R['nyt'][tag]['diff_ci'], flush=True)
split(dens_ga, 'H2_review')
split(mbo, 'H2b_merged_by_other')
split({u['repo']: 1.0 if role.get(u['repo']) == 'core' else 0.0 for u in trt_ad}, 'H4_core_vs_peripheral')
size = {}
for u in trt:
    pre = [madd(u['g'], -k) for k in range(1, 13)]
    size[u['repo']] = len(set().union(*[set(P[u['repo']]['panel'].get(m, {}).get('human_ids', [])) for m in pre]))
split(size, 'team_size')

# diffusion, stricter identity: second adopter must have >= 3 pre-period PRs under its own id
def second_strict(u):
    d = P[u['repo']]; c = E.top_author(d, u['g']); first = {}
    for k, lst in d.get('trailer_people', {}).items():
        if k in ('claude', 'cursor', 'codex', 'aider', 'copilot_trailer'):
            for m, w in lst:
                first[w] = min(first.get(w, '9999'), m)
    a = ad[u['repo']]
    others = sorted(m for w, m in first.items() if w != a and c.get(w, 0) >= 3 and m <= '2026-10')
    if not others:
        return None
    b = others[0]; g = u['g']
    return max(0, (int(b[:4]) * 12 + int(b[5:7])) - (int(g[:4]) * 12 + int(g[5:7])))
tert = np.percentile(list(size.values()), [33.3, 66.7])
D = collections.defaultdict(list)
for u in trt_ad:
    s = second_strict(u); sz = size[u['repo']]
    st = 'small' if sz <= tert[0] else ('mid' if sz <= tert[1] else 'large')
    D[(role[u['repo']], st)].append(s); D[(role[u['repo']], 'all')].append(s); D[('all', 'all')].append(s)
R['diffusion_strict'] = {f'{k[0]}|{k[1]}': {'n': len(v), 'within_6m': float(np.mean([x is not None and x <= 6 for x in v])),
                         'within_12m': float(np.mean([x is not None and x <= 12 for x in v])),
                         'median_if_any': float(np.median([x for x in v if x is not None])) if any(x is not None for x in v) else None}
                         for k, v in sorted(D.items())}
R['team_size_terciles'] = [float(x) for x in tert]
print(json.dumps(R['diffusion_strict'], indent=0))
for k in list(R['nyt']):
    v = R['nyt'][k]
    for x in ([v] + [v.get('low'), v.get('high')]):
        if isinstance(x, dict):
            x.pop('_boot_post', None)
json.dump(R, open(os.environ.get('OUT', 'results/results.json'), 'w'), indent=1, default=float)

# R6 channel split (pre-registered robustness): first channel = coding-agent trailer (Claude/Cursor/Codex/Aider)
# vs Copilot co-author trailer (mostly squash merges with accepted Copilot suggestions / Copilot agent commits).
def first_ch(u):
    f = P[u['repo']]['first']
    return min((f[k]['month'], k) for k in ('claude', 'cursor', 'codex', 'aider', 'copilot_trailer') if k in f)[1]
agent_arm = [u for u in trt if first_ch(u) != 'copilot_trailer']
cop_arm = [u for u in trt if first_ch(u) == 'copilot_trailer']
R['channel'] = {}
for nm, arm in (('agent', agent_arm), ('copilot', cop_arm)):
    R['channel'][nm] = {
        'H1_nyt': run(arm, NYT, post=range(0, 6), label=f'NYT {nm}-arm H1 e0..5'),
        'H1_nyt_e1_5': run(arm, NYT, post=range(1, 6), label=f'NYT {nm}-arm H1 e1..5'),
        'H3_team_nyt': run([u for u in arm if ad.get(u['repo'])], NYT, kind=('minus_who', lambda u: ad[u['repo']]),
                           ckind='prs_human', post=range(1, 6), label=f'NYT {nm}-arm teammates e1..5'),
        'H1_all': run(arm, C_all, label=f'ALL-controls {nm}-arm H1 e0..12'),
    }
    for v in R['channel'][nm].values():
        v.pop('_boot_post', None)
json.dump(R, open(os.environ.get('OUT', 'results/results.json'), 'w'), indent=1, default=float)

# ---- Extra run (Neon decision 6): longer NYT horizon using random-frame later adopters (2025-10..2026-10),
# and a discovery-free replication (treated = random frame repos that adopted in 2025-02..09).
R['extra'] = {'n_frame_trailer': len(ftrt), 'n_later': len(later),
              'later_by_quarter': dict(collections.Counter(u['g'][:4] + 'Q' + str((int(u['g'][5:7]) - 1) // 3 + 1) for u in later))}
R['extra']['H1_nyt_e0_11'] = run(trt, NYT, post=range(0, 12), label='EXTRA NYT H1 e0..11')
R['extra']['H1_nyt_e6_11'] = run(trt, NYT, post=range(6, 12), label='EXTRA NYT H1 e6..11')
R['extra']['H3_team_nyt_e1_11'] = run(trt_ad, NYT, kind=('minus_who', lambda u: ad[u['repo']]), ckind='prs_human',
                                      post=range(1, 12), label='EXTRA NYT teammates e1..11')
NYT_late = later + ftrt + trt
fr_ctrl = [u for u in units if u['arm'] in ('later_frame_trailer', 'later_frame_botpr', 'frame_trailer')]
if len(ftrt) >= 20:
    R['extra']['discovery_free_nyt_e0_5'] = run(ftrt, fr_ctrl, post=range(0, 6), label='EXTRA discovery-free NYT e0..5')
    R['extra']['discovery_free_nyt_e0_11'] = run(ftrt, fr_ctrl, post=range(0, 12), label='EXTRA discovery-free NYT e0..11')
    R['extra']['discovery_free_never'] = run(ftrt, nev, label='EXTRA discovery-free vs never-marked e0..12')
# n of NYT controls available per event time for the earliest cohorts
cnt = {}
gt = [E.MI[u['g']] for u in trt]; gcv = np.array([gidx(u) for u in NYT])
for e in range(0, 12):
    cnt[e] = int(np.mean([np.sum(gcv > g + e) for g in gt]))
R['extra']['mean_nyt_controls_by_e'] = cnt
print('mean NYT controls by e', cnt)
for v in R['extra'].values():
    if isinstance(v, dict):
        v.pop('_boot_post', None)
json.dump(R, open(os.environ.get('OUT', 'results/results.json'), 'w'), indent=1, default=float)
