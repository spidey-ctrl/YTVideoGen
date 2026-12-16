# 08: Channel Plan files

**What to build:** the Channel Plan as files: entries with the statuses Story Idea, Shortlisted, Chosen, Scripted, Animatic approved, Final approved, Uploaded, Measured, a Rejected status with a one-line reason, and per-entry metrics (watch-through, 7-day views). A CLI reads and updates it. The schema is the contract for the Writer and the UI (ADR 0003).

**Blocked by:** 07 First full Short.

**Status:** done

- [x] Plan files and schema documented
- [x] CLI lists entries by status and moves an entry on only when its stage has passed
- [x] Rejected Ideas are kept with their reason
- [x] Metrics can be added to an entry by hand

## Comments

2026-12-10: built `studio/plan.py` and `tests/test_plan.py` (6 tests through the command). Plan file: `plan/plan.json`. A move to `scripted`, `animatic_approved` or `final_approved` needs the Short's approval record, and `measured` needs metrics. `uploaded` has no file to check, so the human's `move` is the record. Not built: niche records, which ticket 09 adds when it fills the first Plan. Ticket 10 backfills story_01.
