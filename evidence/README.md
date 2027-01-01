# EvidenceMatch v5.3 | Build with Codex One-Month Challenge

Ramneek Singh | GeeksforGeeks | Reviewed January 1, 2027 | Supplied deadline January 5, 2027

The [public EvidenceMatch repository](https://github.com/gabaramneek/EvidenceMatch) and [v5.3-submission release](https://github.com/gabaramneek/EvidenceMatch/releases/tag/v5.3-submission) are available. **Ship and Automate are complete.** The workshop date is unconfirmed. Check the one-month window against the actual workshop date, development start and submission date before claiming eligibility.

## Lifecycle

| Stage | Work and supporting evidence |
|---|---|
| Understand | Completed. Keyword matching can reward vague claims and overlook equivalent experience. Recruiters need traceable passages and retain the final decision. See [business requirements, section 1](../docs/EvidenceMatch-Project-Documentation.pdf). |
| Plan | Completed. Reuse a local library, confirm a job checklist, inspect matches and review the shortlist. Route unreadable or incomplete evidence to a person. See [workflow](../README.md) and sections 2 and 3 of the project PDF. |
| Build | The application was completed across [nine preserved versions](snapshot-manifest.json), from the first matching prototype through job archive and restore. December Codex provenance remains limited. See the separate [January Codex session](codex-session.md). |
| Test | [23 offline tests passed](test-results.txt). The local server and fixed demo responded successfully. The entrant reported separate live results and an interrupted batch below. |
| Review | Codex inspected permissions, provider requests, quote checks, failure handling, packaging and setup. [Review findings and documentation fixes](review.md) include a Windows launcher fallback and disclosure of the advanced provider path. |
| Document | Checked the [README](../README.md), [AGENTS.md](../AGENTS.md), [challenge guide](../challenge/CHALLENGE-GUIDE.md), five-page [original PDF](../docs/EvidenceMatch-Project-Documentation.pdf) and this evidence pack. Follow the README for current navigation and setup. |
| Ship | **Complete.** The entrant verified public access to [v5.3-submission](https://github.com/gabaramneek/EvidenceMatch/releases/tag/v5.3-submission). Download the source ZIP and follow the [quick start](../README.md). The archive preserves commit `ebd4ff2` at publication, including the earlier pending status. The later release confirmation is recorded on `main`. |
| Automate | Hosted verification complete. [GitHub Actions run 53147266054](https://github.com/gabaramneek/EvidenceMatch/actions/runs/53147266054) passed on January 1, 2027 for commit `8bbec85` in 14 seconds. The [workflow](../.github/workflows/tests.yml) installs dependencies and runs unittest on Ubuntu with Python 3.12. |

## Development history and models

The [manifest](snapshot-manifest.json) records nine December 9-16, 2026 archives. Their Git commits were imported on January 1, 2027 in version order. A tenth commit prepared the submission. All ten dates reflect January work. The original ZIPs were unavailable for an independent checksum comparison.

The project PDF credits ChatGPT with requirements, implementation and debugging. The exact December model and earlier Codex usage are unverified. The [Codex record](codex-session.md) covers review, testing, documentation and packaging only.

The main live workflow uses Google Gemini `gemini-3.5-flash-lite` by default. The entrant selected it for free-tier prototype access. The separate advanced prototype defaults to OpenAI `gpt-4.1-mini`. Neither runtime provider was called during this review.

## Test outcomes

**Offline.** The fixed [reference](../challenge/reference.json) places Nisha Rao on the suggested shortlist with 2/4 keyword phrases and Dev Mehra in Needs review with 4/4. The demo validates prewritten labels against fictional PDFs. It measures neither live model accuracy nor hiring suitability.

**Live, reported by the entrant.** Separate Gemini runs placed Nisha on the suggested shortlist and Dev in Needs review. A five-CV batch stopped with HTTP 503. There is no verified complete live batch or accuracy statistic. A provider failure leaves a CV unassessed.
