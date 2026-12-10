# 08: Channel Plan files

**What to build:** the Channel Plan as files: entries with the statuses Story Idea, Shortlisted, Chosen, Scripted, Animatic approved, Final approved, Uploaded, Measured, a Rejected status with a one-line reason, and per-entry metrics (watch-through, 7-day views). A CLI reads and updates it. The schema is the contract for the Writer and the UI (ADR 0003).

**Blocked by:** 07 First full Short.

**Status:** needs-triage

- [ ] Plan files and schema documented
- [ ] CLI lists entries by status and moves an entry on only when its stage has passed
- [ ] Rejected Ideas are kept with their reason
- [ ] Metrics can be added to an entry by hand
