# Process: every step runs from written instructions

## Problem
- `AGENTS.md` names four subagents, but none has a definition. Each prompt was written on the spot.
- The Shot-judging request was made by a throwaway script that copied the header of an earlier request.
- Retry limits, the "passing Shots did not change" check and the pass count were tracked by hand.
- New art is first tried inside the Short, so faults appear after 40 Shots are planned around it.
  Short 3 batches 2-5: 1 of 24 Shots passed on the first try.

## Goal
The human gives a ticket or says "continue". The Studio says which role runs next and with which files.
No agent's instructions are composed during a run.

## Rules kept
All of `AGENTS.md`. Pass marks change only on the human's word.

## Order
01 role files, 02 Shot judging by script, 03 next-step command and build loop,
04 calibration, 05 art approved before it is planned with. Short 3 is paused until 03 is done.
