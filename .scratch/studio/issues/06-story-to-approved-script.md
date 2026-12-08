# 06: From Story proposals to an approved script

**What to build:** the human picks one of three Stories and approves a fact-checked script (Approval Stop 1).

**Blocked by:** 03 One beat from script to finished clip.

**Status:** done

- [x] Writer proposes three Stories and writes the chosen one with its claim list
- [x] Critic checks every claim against its source and judges the script
- [x] Length and word count checked by script
- [x] Nothing further runs until the human approves

## Comments

2026-12-08: done (30 tests pass). The first Story is `shorts/story_01`: the human chose B ("B and approve") and approved the final script and claim list ("yes approve").

Weak points the Critic noted and passed: "no glue and no screws" is inferred; the child opening the valve rests on one source (DESY); line n10, "to test its grip, eight horses lined up", reads awkwardly.

Still open: `studio/script.py` and `studio/check.py` each implement the retry limit and the verdict reading.
