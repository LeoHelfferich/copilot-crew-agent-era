# Preliminary results (bootstrap 99 draws; final will use 999). Ratio-form CS DiD, outcome human merged PRs/month.
Sample: 24,882 old repos with agent markers in 1,123 GH Archive hours (Feb–Oct 2025) → frame (merged PRs by ≥2 authors in ≥3 sampled 2024 hours) → git-panel screens → 2,103 treated teams (cohorts 2025-02..09: 73,177,338,392,315,366,255,187). Never-marked controls: 311 eligible (from 4,000 random frame repos; 25% of active old repos had markers by 2026). Later-treated controls: 181. First channel: Copilot co-author trailer 1,664, Claude 396, Cursor 36, Aider 7. Bot-PR arm 106.

ALL controls (never + not-yet), e0..12: +27.8% [+16.5,+38.4], placebo e-12..-7 −1.7% [−5.5,+1.7]. Event path rises steadily from e0 (+8.6) to e12 (+80).
NEVER-marked only: +53.8% [+34.5,+75.7], placebo −28.5% [−37.5,−18.1]; path from −37% at e−12 to +87% at e12 (monotone divergence → strong pre-trend).
Active humans/month (ALL): +29.7%; equal-weight per repo: +89%.
NOT-YET-TREATED only, e0..5 (pre-registered R1): +1.0% [−5.2,+9.3], placebo +1.1% [−3.5,+4.0]; leads e−6..−1 within ±1%; e0 +6.4% [3,9]; e1..5 ≈ 0 (−0.1% [−5.9,+6.4]).
  all PRs incl. bots +2.1% [−2.7,+7.9]; active humans +1.2% [−2.3,+4.8]; reverts +7.7% [−6.8,+35].
  H3 teammates (team minus adopter) vs full controls e1..5: −0.8% [−6.9,+6.3]; vs controls minus top author −0.1% [−7.6,+10]; adopter own PRs +3.4% [−6.6,+17.5].
  H2 review intensity (2024 GH Archive, non-author reviews per merged PR, median 2.11): low −2.5% [−9.5,+6.5], high +2.5% [−4.0,+8.3]; diff log 0.05 [−0.06,+0.14].
  H2b merged-by-other (merge-commit repos, n=755): low 0.0%, high −4.5%; diff −0.05 [−0.15,+0.06].
  H4 core adopter (n=896) +1.8% vs peripheral (n=1,206) +0.5%; diff 0.01 [−0.07,+0.11].
  Team size (median 20 distinct humans/12 months): small −1.4%, large +1.4%; diff 0.03 [−0.08,+0.13].
  Channel: coding-agent arm (n=439) +4.9% [−2.9,+15.2] (e1..5 +5.2% [−4.4,+19.2]; teammates +3.8% [−4.8,+13.6]); Copilot-trailer arm (n=1,664) −0.5% [−5.5,+7.2] (teammates −2.7% [−9.0,+5.7]).
  ALL-controls by channel: agent +34.1%, copilot +25.1% (same selection pattern).
Bot-PR arm (n=106, never+later controls): −1.8% [−20,+14], placebo −16.7% (unreliable).
Diffusion (strict: second human with ≥3 pre-period PRs starts using a trailer): within 6 months 54%, within 12 months 71%, median 3 months if any. Core-first 43%/60% (median 4 mo) vs peripheral-first 62%/80% (median 2 mo). Within team-size terciles: small core 35% vs peripheral 45%; mid 45% vs 58%; large 58% vs 76% (6-month shares). Descriptive only.
Paper benchmark: −7 to −11% average, growing to ≈ −22% (7 of 32 PRs) by month 12.
