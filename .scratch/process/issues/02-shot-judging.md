# Shot judging by script

Status: ready-for-human
Blocked by: 01

## What to do
Add studio/judge.py. It writes request.md from the Shot plan and one tracked checklist file, reads verdict.json, counts a missing file or check as FAIL, records tries per Shot, stops after two retries, and keeps the pass of an unchanged Shot. The checklist starts as the eight checks used on Short 3.

## Done when
Unit tests cover each rule. The human has approved the checklist.

## Comments
Built and unit-tested. Waiting for the human to approve `studio/shot_checks.md`; ticket 03 stays blocked until then.
