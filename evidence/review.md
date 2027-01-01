# Review notes — January 1, 2027

Scope: targeted inspection of the preserved v5.3 source, setup guide, test coverage and clean release contents, not a comprehensive security audit.

- Server entry point binds to 127.0.0.1; the prototype has no public multi-user authentication and should not be hosted with actual candidate data.
- Gemini key is read from the local environment; no credentials or working SQLite database are packaged. Archived snapshots were scanned for common key and private-key literal patterns; none matched. Pattern checks are not guarantees.
- Candidate import is local; live provider calls require explicit permission. The selected extracted text is still potentially identifying; the app does not guarantee automatic redaction. Use only supplied fictional CVs for the challenge.
- Quote validation checks exact evidence presence and checklist coverage. Missing or unsupported assessment evidence goes to review. A quote does not independently verify experience or certification.
- Provider errors and unreadable text are explicitly unassessed; HTTP 503 was observed during the owner's live batch. Running the offline reference is not a substitute for claiming live success.
- Found outdated README title and old Final Test labels in the documentation. Corrected README and challenge guide to Match Candidates and restored the actual four-tab order. Added safer ignore rules, agent instructions and CI. No application code, fictional CV, or matching logic changed.
- Remaining risks: CV text is stored unencrypted on the local machine; no OCR; model failures and variable interpretations; public hosting would need security and privacy design. A full live five-CV batch was never verified.

Automated checks: see test-results.txt. Formal Codex review and hosted CI execution are still separate evidence items: complete from real sessions before submission.
