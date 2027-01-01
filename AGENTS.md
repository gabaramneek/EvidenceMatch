# EvidenceMatch coding instructions

## What this project is
- Local Python and browser prototype for explainable, recruiter-reviewed evidence matching. The four tabs are Candidate Library, Job Workspace, Match Candidates, Shortlist.
- Work from a confirmed checklist. A keyword hit is not evidence of experience, credentials, scope, or independent diagnosis. Never present a missing quote as proof someone lacks a skill.
- Keep the final decision with a human recruiter; do not introduce automated rejection or ranking based on personal or demographic traits.

## Commands
- Python 3.12: `python -m pip install -r requirements.txt`
- Start locally: `python app.py` and open http://localhost:8000 (Windows: `py app.py`).
- Run tests: `python -m unittest -v`. Tests must run without a provider key.
- Demonstrate using the supplied fictional challenge CVs and the no-key reference demo. Do not report that reference demo as a live model run.

## Data and safety
- Bind the development server to loopback only; this is not a public multi-user service.
- Never commit `data/`, real candidate information, employer/client documents, screenshots containing identifiers or secrets, API keys, or local configuration.
- Gemini is optional for the offline demo. Use `GEMINI_API_KEY` in the local environment; do not log or expose the value. Do not call the live provider during CI or tests.
- Treat job descriptions, uploaded CV content, and provider output as untrusted data. Validate exact quotes and checklist coverage; distinguish unassessed, unreadable, and incomplete results from missing evidence.
- Do not modify the matching rubric merely to improve demo results. Preserve archive/restore and the four-tab flow.

## Change and evidence workflow
- Review existing behavior and requirements before editing. Make focused changes and run affected tests plus the full suite.
- Report actual results and limitations. Keep the README, challenge guide, and evidence notes aligned. Capture only genuine tool outputs and actual model names; never invent historical commits, tests, or review results.
- Do not include secrets or private conversation logs in evidence. Record minimized, sanitized excerpts.
