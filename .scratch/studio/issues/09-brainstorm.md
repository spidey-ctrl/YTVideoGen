# 09: Brainstorm: Theme to ranked Story Ideas

**What to build:** the human gives a Theme and the Writer returns Story Ideas scored on Hook, Drawable, Mechanism shown, Sourced, Novel, Fits the Look and Proven elsewhere, each score with its reason. Proven elsewhere comes from competitor channels the human pastes in. Rejected Ideas are never proposed again. The first Plan holds 2 candidate niches at 3-4 Shorts each.

**Blocked by:** 08 Channel Plan files.

**Status:** done

- [x] Scores and reasons saved to the Plan
- [x] Critic checks the sources of the top Ideas
- [x] Free tools only

## Comments

2026-12-10: built `studio/brainstorm.py` and `plan niche`, with 8 brainstorm tests through the commands. First Theme `plan/themes/niche_scout` (6 competitor channels in `plan/competitors.md`): the Writer proposed 9 Ideas in 3 niches, the checks passed, and a fresh Critic passed the sources of the top 3 (`out/brainstorm/niche_scout/review/`, not in git). The human chose two niches: `old_trick` (Old trick, hidden science) and `hoax_con` (Hoax and con), 3 Shorts each. All 9 Ideas are in the Plan as `idea`, including the 3 of the niche not chosen.

Open: "Proven elsewhere" rests on titles and counts only, because YouTube would not load for any competitor channel; nothing was learned about @semigeniuss, @afterhourtheories, @KnoxClips7000 or @JohnnySlacks. Only the top 3 Ideas have checked sources. Plan entries name their niche in words while `plan niche` uses ids; ticket 13's review must match them.
