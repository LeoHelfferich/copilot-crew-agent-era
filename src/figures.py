"""Fine single-colour line figures from results/results.json."""
import json, sys, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'results/results.json'))
C = '#1f3a5f'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.edgecolor': '#555', 'axes.linewidth': 0.6, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6})
os.makedirs('figures', exist_ok=True)

def path(res, lo=-12, hi=12):
    es = [e for e in range(lo, hi + 1) if res['event'].get(str(e)) and res['event'][str(e)][0] is not None]
    return es, [res['event'][str(e)][0] for e in es], [res['event'][str(e)][1] for e in es], [res['event'][str(e)][2] for e in es]

# 1) fair comparison: NYT event study e-12..+5 (+ extension to 11, dashed)
fig, ax = plt.subplots(figsize=(7.5, 4.2))
ex = R.get('extra', {}).get('H1_nyt_e0_11') or R['nyt']['H1']
es, y, a, b = path(ex, -12, 5)
cut = [i for i, e in enumerate(es) if e <= 5]
ax.fill_between([es[i] for i in cut], [a[i] for i in cut], [b[i] for i in cut], color=C, alpha=0.10, lw=0)
ax.plot([es[i] for i in cut], [y[i] for i in cut], color=C, lw=1.2, marker='o', ms=2.5)
rest = []  # e > 5 not shown: NYT controls thin out (Neon review 3)
if len(rest) > 1:
    ax.fill_between([es[i] for i in rest], [a[i] for i in rest], [b[i] for i in rest], color=C, alpha=0.05, lw=0)
    ax.plot([es[i] for i in rest], [y[i] for i in rest], color=C, lw=0.9, ls='--')
ax.axhline(0, color='#888', lw=0.6); ax.axvline(-0.5, color='#888', lw=0.6, ls=':')
ax.axhspan(-11, -7, color='#999', alpha=0.12, lw=0)
ax.text(-11.8, -9, 'Copilot-Studie (2022): −7 bis −11 %', va='center', fontsize=8, color='#555')
ax.set_xlabel('Monate relativ zum ersten Agenten-Commit im Team'); ax.set_ylabel('Gemergte PRs vs. Vergleichsteams (%)')
ax.set_title('Fairer Vergleich: Teams, die später anfangen', loc='left', fontsize=11); ax.set_xticks(range(-12, 6, 2))
fig.tight_layout(); fig.savefig('figures/fig1_event_study_nyt.png', dpi=200); plt.close(fig)

# 2) selection illusion: three control choices
fig, ax = plt.subplots(figsize=(7.5, 4.2))
for res, ls, lab in ((R['R2_never'], ':', 'vs. Teams ohne Marker'), (R['H1'], '--', 'vs. alle Vergleichsteams'),
                     (R.get('extra', {}).get('H1_nyt_e0_11') or R['nyt']['H1'], '-', 'vs. Teams, die später anfangen')):
    es, y, a, b = path(res, -12, 12 if ls != '-' else 5)
    ax.plot(es, y, color=C, lw=1.1, ls=ls, label=lab)
ax.axhline(0, color='#888', lw=0.6); ax.axvline(-0.5, color='#888', lw=0.6, ls=':')
ax.set_xlabel('Monate relativ zum ersten Agenten-Commit im Team'); ax.set_ylabel('Gemergte PRs (%)')
ax.set_title('Dieselben Teams, drei Vergleichsgruppen', loc='left', fontsize=11)
ax.legend(frameon=False, fontsize=8, loc='upper left')
fig.tight_layout(); fig.savefig('figures/fig2_selection_illusion.png', dpi=200); plt.close(fig)

# 3) teammates vs adopter vs team (NYT, e1..5) and moderators: dot-and-whisker
rows = [('Ganzes Team (e0–5)', R['nyt']['H1']), ('Kollegen ohne Adopter (e1–5)', R['nyt']['H3_team_full']),
        ('Coding-Agent-Arm (Claude/Cursor/Aider)', R['channel']['agent']['H1_nyt']),
        ('Copilot-Co-Author-Arm', R['channel']['copilot']['H1_nyt']),
        ('Viel Review', R['nyt']['H2_review']['high']), ('Wenig Review', R['nyt']['H2_review']['low']),
        ('Erster Adopter = Kern-Entwickler', R['nyt']['H4_core_vs_peripheral']['high']),
        ('Erster Adopter = Randmitglied', R['nyt']['H4_core_vs_peripheral']['low'])]
RA = json.load(open('results/random_arm_extra2.json')) if os.path.exists('results/random_arm_extra2.json') else None
if RA:
    rows += [('Zufallsstichprobe, Team (e0–5, n=%d)' % RA['n']['treated'], RA['fair_e0_5']),
             ('Zufallsstichprobe, Kollegen (e1–5)', RA['teammates_e1_5']),
             ('Zufallsstichprobe, Team (e0–11)', RA['fair_e0_11'])]
fig, ax = plt.subplots(figsize=(7.5, 5.2))
for i, (lab, res) in enumerate(rows[::-1]):
    ax.plot(res['post_pct_ci'], [i, i], color=C, lw=1.0); ax.plot([res['post_pct']], [i], 'o', color=C, ms=3.5)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=8.5)
ax.axvline(0, color='#888', lw=0.6); ax.axvspan(-11, -7, color='#999', alpha=0.12, lw=0)
ax.set_xlabel('Veränderung gemergter PRs (%, 95 %-KI); grau: Copilot-Studie 2022', fontsize=9)
ax.set_title('Kein Einbruch, in keiner Untergruppe', loc='left', fontsize=11)
fig.tight_layout(); fig.savefig('figures/fig3_subgroups.png', dpi=200); plt.close(fig)
print('ok')
