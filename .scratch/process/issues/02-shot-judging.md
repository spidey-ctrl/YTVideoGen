# Shot judging by script

Status: done
Blocked by: 01

## What to do
Add studio/judge.py. It writes request.md from the Shot plan and one tracked checklist file, reads verdict.json, counts a missing file or check as FAIL, records tries per Shot, stops after two retries, and keeps the pass of an unchanged Shot. The checklist starts as the eight checks used on Short 3.

## Done when
Unit tests cover each rule. The human has approved the checklist.

## Comments
Built and unit-tested. The human approved `studio/shot_checks.md` with the 7% margin on 2026-12-14: "yes, approve it with the 7% margin".
