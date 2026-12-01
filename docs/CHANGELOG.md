# Plan changes

- 2026-11-23: v0 → prereg v1 after Neon design review (N1–N6 in prereg).
- 2026-11-23 (before outcomes): clone window starts 2023-06 instead of 2022-09 (disk/time; still ≥ 12 pre-months
  for every cohort and for the 2024 control window). Eligibility is unchanged.
- 2026-11-23 (before outcomes): **common sampling frame** for treated and never-marked controls: merged PRs by
  non-bot authors in ≥ 3 sampled GH Archive hours of Feb 2024 – Jan 2025 (every 7th hour), by ≥ 2 distinct authors.
  Reason: controls could only be drawn this way, so treated repos must pass the same pre-treatment filter to be
  comparable. Uses pre-treatment information only. Robustness without the frame is reported.
- 2026-11-23 (before outcomes): H2 review density via unauthenticated search runs at ~5 repos/min, so it is
  computed on a seeded random subset of frame-eligible treated repos (as many as finish), not on all.
- 2026-11-23 (before outcomes): never-marked control pool = seeded random 4,000 of 127,621 frame repos
  without any 2025 marker hit (cloning budget).
- 2026-11-23 (before outcomes): unauthenticated search ran at ~1 repo/min (not 5), so the `review:approved` share
  can only cover a small random subset. **Primary H2 moderator switched** to review intensity from GH Archive in the
  same sampled 2024 hours as the frame: PR reviews by someone other than the PR author per merged PR
  (both counted in the same hours, so the ratio is unbiased by sampling). Median split as pre-registered.
  The search-based approved share is kept as a validation on the subset (correlation reported).
- 2026-11-23 (after first look, BOOT=99): never-marked controls show a strong pre-trend (placebo −28 %, treated
  repos grow steadily relative to never-marked ones from e = −12 on). The pre-registered "all controls" H1 is
  therefore not credible as causal. Added not-yet-treated (NYT) versions of every key contrast over e = 0..5
  (the pre-registered R1 window, which Neon had called the most important check), plus a team-size moderator and
  a stricter diffusion count. NYT event-time estimates beyond e = 5 are not interpreted (control pool changes).
- 2026-11-23: R6 channel split run: 1,664 of 2,103 treated teams have a `Co-authored-by: Copilot` trailer as the
  first signal (mostly squash merges with accepted Copilot suggestions / Copilot-agent commits), 439 a coding-agent
  trailer (Claude 396, Cursor 36, Aider 7). Both arms reported.
- 2026-11-23 (Neon review 2, decision 6): extra run. Random frame repos that carry markers (previously dropped as
  "not never-marked") are now kept: as not-yet-treated controls before their adoption month, as later-treated
  controls (adoption 2025-10..2026-10) to extend the NYT horizon to e = 0..11, and as a discovery-free treated
  sample (random frame repos adopting 2025-02..09). 6,000 more random frame repos cloned for this.
- 2026-11-23 16:00: extra run 2: clone 27,000 more random frame repos
  (seeded continuation of the same shuffle, positions 10,000+) to grow the discovery-free random-sample arm.
- 2026-11-23 ~20:00: extra run 2 capped. The clone job stalled at 19,275 of 27,000 positions of the seeded random
  list (plus 468 already-present repos); stopped manually, not re-cloned. The cap is a prefix of a random
  order, so non-selective. Totals: 29,556 random frame repos; random arm 423 treated (was 134), 2,762 NYT
  controls, 2,204 never-marked. Results: results/random_arm_extra2.json; Neon review 4 in docs/. Headline unchanged.
