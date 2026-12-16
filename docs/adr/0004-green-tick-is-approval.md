# A green tick in the Studio UI counts as the human's approval

Rule 6 used to require the human's typed words in `--approve`. The human chose a green tick in the UI instead, since a click is as deliberate as typing. The risk is an agent approving its own work, which would break rule 2, so the tick has conditions.

1. Only the UI's own approve action writes an approval. No command an agent runs can.
2. The tick is disabled until the item has been opened (script scrolled, video played to the end).
3. Any later change to the approved file clears the approval.
4. An optional note is stored with the tick.
5. The approval records the time. The only user is the human, on this Mac.

## Consequences

- The `--approve` command stays for the CLI path, and both write the same approval record.
- Condition 1 needs a check that agent-run commands cannot reach the approve action.
