# EvidenceMatch — lifecycle and development evidence

**Project:** EvidenceMatch v5.3, GeeksforGeeks Build with Codex One-Month Challenge.  
**Entrant:** Ramneek Singh. **Submission deadline supplied by entrant:** January 5, 2027.  
**Evidence compilation:** January 1, 2027.

This pack is a factual retrospective of the retained development artifacts and the owner's described tests. It does not claim that every historical step ran in the Codex application or claim an unverified model identity. Complete the Codex session evidence in [codex-session.md](codex-session.md) using actual tool output before submitting.

## Eight stages

| Stage | Work performed | Evidence and status |
|---|---|---|
| Understand | Keyword-only recruitment can miss genuine experience and reward vague claims; candidate decisions need visible support. | [Business requirements](../docs/EvidenceMatch-Project-Documentation.pdf), section 1. |
| Plan | Reusable CV library, recruiter-confirmed job checklist, evidence review, final shortlist. Human review and unreadable-file handling; fictional rotating-equipment case. | [README](../README.md), [challenge guide](../challenge/CHALLENGE-GUIDE.md), December version snapshots. |
| Build | Python HTTP server, HTML/JavaScript interface, local SQLite, PDF/DOCX ingestion; optional Gemini structured evaluation with exact-quote validation. | Source in repo; see [snapshot manifest](snapshot-manifest.json). |
| Test | 23 unit and HTTP-route tests; offline challenge reference; two live assessments reported by entrant. | [test log](test-results.txt), [challenge reference](../challenge/reference.json). |
| Review | Entrant tested archive/restore, navigation and live assessment; review of local binding, key handling, consent, quote validation and failure semantics during submission preparation. | [review notes](review.md). Separate Codex code review evidence must be added from the actual session. |
| Document | README, challenge guide, original project PDF, AGENTS.md and this pack. | [Original documentation](../docs/EvidenceMatch-Project-Documentation.pdf); latest README and guide supersede earlier tab names. |
| Ship | Version 5.3 runnable local archive, application files unchanged. Public repo and release still need to be published by entrant. | Fresh setup in [README](../README.md). Public URL to record once verified. |
| Automate | GitHub Actions configured to run the test suite on pushes, pull requests and manual dispatch, without a model credential. | [Workflow](../.github/workflows/tests.yml); local test command verified; hosted run pending publication. |

## Why these models and tools

- **Development assistance:** ChatGPT-assisted implementation and iteration in December, including code generation/edits, test execution, file packaging and documentation. The exact historical OpenAI model and use of the standalone Codex interface are not established by the retained ZIPs; do not guess. Record the actual selected Codex model and session evidence from the final review and automation verification.
- **Application runtime:** Google Gemini `gemini-3.5-flash-lite` (configurable via `GEMINI_MODEL`) generates job criteria and evaluates selected CV text. The free tier was chosen for accessible testing. It is separate from development assistance. The guidelines provided by the entrant require Codex to build and lifecycle evidence, but do not explicitly mandate an OpenAI runtime. Disclose Gemini transparently.
- **No-key demonstration:** deliberately fixed reference report, not an AI inference result and not a model benchmark.
- **Capabilities demonstrated in the code:** multi-file library, extraction, reuse of validated criteria, structured model responses, exact-quote checking, bounded retry and error handling, offline example, user-confirmation gates.

## Results and limitations

The illustrative scenario compares Dev Mehra (4/4 fixed keyword phrases, insufficient evidence for the required hands-on diagnosis and current certification) with Nisha Rao (2/4 phrases, direct documented diagnosis and stated credentials). In separate live runs, the entrant observed Nisha on the suggested shortlist and Dev in Needs review. The five-CV live batch did not finish because Gemini returned HTTP 503; it does not establish a completed five-candidate result or any accuracy statistic. A temporary provider error is not a failed candidate. A quote verifies text presence, not the truth of a claim.

## Commit provenance

The original project was delivered as versioned archives from December 9–16, 2026, not as a recorded Git repository. The preserved genuine snapshots were imported into Git on January 1, 2027 in version order, and a submission-preparation commit follows. Commit timestamps reflect the actual import dates; see each commit description and the [SHA-256 snapshot manifest](snapshot-manifest.json). No historical Git dates or original Codex logs were fabricated. This is a reconstructed version history, not a contemporaneous December Git history.

## Before submission

Confirm the public GitHub URL and release download work while signed out; confirm the hosted CI result; complete actual Codex session evidence; check the original workshop window and any additional organizer guidance. Never submit private working CVs, SQLite data, credentials, or private chat transcripts.
