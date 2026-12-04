[![Undervisited Radar](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/Radz91/roblox-radar/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/Radz91/roblox-radar/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

# Undervisited Radar

Entry for the make.fun bounty
[Undervisited Radar: Rank the Next Roblox Breakout](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4).

`main.py` (Python 3.13, standard library only) reads each `/input/<id>.in` snapshot and writes
`/output/<id>.out` as `{"ranked": [...]}`: up to 10 games under 25,000 visits most likely to pass
100,000 visits within 30 days.

How it works:

1. **Week gate.** Platform drift = trimmed mean of the 14-day log-slope of established games
   (25k+ visits, 30+ days old), per week. Below -0.11 the week is treated as "nothing broke out"
   and the list is empty. Above 0.10 the week is viral and the list is always 10 long.
2. **Per-game features.** Recent level, 7/10/14-day log-growth and R², a one-day-spike detector
   (a spike is replaced by its pre-spike level, since spikes fade), launch age, favorites share,
   session length, the recent level against the visits still needed, and platform drift.
3. **Model.** Logistic regression fitted on the kit's 12 practice weeks, weights inlined in `W`.
   Feature set chosen by backward elimination under leave-one-week-out validation.
4. **List length.** In non-viral weeks, the length that maximises the expected score under the
   model's probabilities.

Run: `python main.py [input_dir] [output_dir]` (defaults `/input`, `/output`).

Leave-one-week-out on the 12 practice weeks (official checker): quiet 0.613 / 0.469 / 0.765,
normal 0.470 / 0.637 / 0.555, viral 0.647 / 0.627 / 0.785, all three empty weeks empty (1.0).
