# The Channel Plan is the spine of the UI

The Studio gets a local web page on the Mac, and the human uses it to give a Theme, pick Stories, run stages and review output. Every screen is a view over the Channel Plan's files and the Short folders the CLI already uses, so the CLI keeps working and the files stay the single record. The Plan is defined first (tickets 08-10) and the screens follow (11-13).

Rejected: building the review UI first (it would run Shorts nobody had chosen on purpose); a phone or hosted UI (needs hosting, which the spec forbids, and the work happens on the Mac anyway); the UI launching agents unattended end to end (spends quota with nobody watching).

## Consequences

- The UI stops at every FAIL and Approval Stop, as the CLI does.
- Scripted stages run directly. Creative stages (Writer, Director, Builder, Critic) are started by the UI as headless agent calls that read named input files and write named output files.
- The Plan schema is the contract between the brainstorm, the Writer and the screens, so changing it later touches all three.
- The UI does not shorten rendering, about 3 hours per Short (ADR 0002), so it must show progress and let the human leave.
