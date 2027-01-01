# EvidenceMatch v5.3 — challenge submission
## Explainable CV review for the GeeksforGeeks Build with Codex One-Month Challenge

EvidenceMatch helps a recruiter see which parts of a CV support a job requirement, even when the CV uses different language. It distinguishes direct evidence from vague claims and missing information. It is a local prototype; it does not reject applicants, verify credentials, or make hiring decisions.

### Quick start on Windows

1. Stop an earlier version with Ctrl+C. For a judge's fresh install, extract the release into a new folder. Do not copy an existing `data` folder or credentials. The app creates local storage automatically.
2. Install Python 3.12 (the tested version), then open PowerShell in the folder containing `app.py`. If you haven't already installed the dependencies, run `py -m pip install -r requirements.txt`. Then run `py app.py`.
   If the Windows launcher reports "No installed Python found", check `python --version`. With a working Python installation, use `python -m pip install -r requirements.txt` and `python app.py` in the same terminal. The January 1 offline review used Python 3.14.9. CI targets 3.12.
3. Open http://localhost:8000. Go to **Match Candidates → Run challenge demo**. No external service or API key is needed for this example.
4. Expand **Nisha Rao** in Suggested shortlist and **Dev Mehra** in Needs review. Their underlying CVs are downloadable from the result. The demo uses five fictional CVs and prewritten reference labels. It is not a live model run.

On macOS/Linux, use `python3` in place of `py`. If port 8000 is already in use, stop the older copy before reopening. Keep the terminal running while using the app.

### Four tabs

- **Candidate Library:** Import up to ten text-based PDFs or Word DOCX files at a time, up to 5 MiB each. Preview the text, download the original, or remove a document. Identical uploads are detected by checksum. Image-only or partly unreadable files go to Needs review; OCR is not included.
- **Job Workspace:** Paste a job description, add a checklist by hand or ask Gemini to suggest one, and confirm which criteria are required or preferred. Source quotes must appear in the job description. Drafts are not eligible for matching.
- **Match Candidates:** Paste the job, confirm the checklist, select the saved CVs, and run the review. Results appear immediately below the controls when the assessment finishes; no tab switch is needed.
- **Shortlist:** Inspect the current review without the input form. Expand each candidate for exact passages, reasoning, and optional follow-up questions.

### Try a live run with the five CVs

1. In **Candidate Library**, upload the five PDFs from `challenge/cvs`.
2. In **Match Candidates**, choose **Load challenge job** or paste `challenge/Rotating-Equipment-Engineer.txt`. No criteria are prefilled. Approve sending the description, then click **Suggest checklist** to generate the criteria with Gemini. Review and confirm the required versus preferred items. Keep SAP PM preferred for this example. **Manual options** is a fallback, not part of the live demo.
3. Select the confirmed job, choose the five fictional CVs only, approve sending the text and checklist to Gemini, and choose **Review selected CVs**. Scroll to the results or open Shortlist. You can use **Stop after current CV** to avoid sending the rest of a batch.
4. Compare live evidence and lanes with the reference results in [Challenge guide](challenge/CHALLENGE-GUIDE.md). Model interpretations can differ. A service error means **unassessed**, not a mismatch.
   
### Configure Gemini privately

Create your key in [Google AI Studio](https://aistudio.google.com/apikey). Stop the app if it is already running. Enter the following in PowerShell, paste your key at its hidden prompt, and start the app **in the same window**:

```powershell
$env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'Paste Gemini API key' -AsSecureString)).Password
py app.py
```

On Bash: `read -rs GEMINI_API_KEY; export GEMINI_API_KEY`, then `python3 app.py`. Closing the terminal clears a key set this way. Do not put it in a code file, repository, screenshot, or chat. The default model is `gemini-3.5-flash-lite`; `GEMINI_MODEL` can override it.

### How the evidence review works

1. The candidate library extracts text once and stores it with the original on the local computer.
2. A recruiter confirms a job-specific checklist. The app uses that saved checklist rather than asking the model to reinterpret the role for every person.
3. For each selected, readable CV, Gemini receives the extracted text and checklist and returns a structured judgment per criterion: **Demonstrated**, **Needs clarification**, or **Not shown**. The prompt asks for equivalent wording, direct evidence, exact scope, and no credit for keywords alone, vague claims, or a course in place of hands-on work or a required credential.
4. Python checks that each criterion was assessed exactly once and verifies quotes against the extracted CV text. An unsupported quote cannot support a **Demonstrated** label. Required items determine the suggested shortlist; a preferred gap does not block it. A shortlist requires at least one confirmed required criterion. A human checks both the evidence and the recommendation.
5. Failed requests and unreadable files go to **Needs review** without a match judgment. Reports are not saved after refresh.

### Privacy, reliability, and limits

The four-tab workflow uses Google Gemini for optional live requests. The separate **Advanced: original prototype** panel can send pasted job and CV text and certificate notes to OpenAI after permission if `OPENAI_API_KEY` is configured. It defaults to `gpt-4.1-mini` unless overridden by `OPENAI_MODEL`. Leave both provider keys unset for the challenge demo. Codex assisted with the submission review. No runtime model is needed for that demo.

- Importing and viewing CVs, manual job setup, and the offline challenge demo do not call an AI provider. Gemini job suggestions send the job description only. The live shortlist sends the saved extracted CV text and confirmed checklist with source quotes. It does not send attachment bytes, filenames, or the full job description. The extracted text itself may contain identifiers, so use fictional CVs for this demo.
- Live testing used the Gemini API free tier. Both earlier readable sample CVs worked in separate live runs on Windows, and one attempt explicitly returned HTTP 503 (service unavailable). A 503 is not proof of a free-tier quota limit. The app retries selected temporary errors with a short delay, counts only completed assessments, and displays a safe error code when available. See [Google's Gemini troubleshooting guide](https://aistudio.google.com/docs/troubleshooting).
- The offline report is a repeatable reference demonstration, not a model benchmark. Quotes show what a person wrote; they do not independently establish truth, experience, or current certification. The model can misunderstand context or show inconsistency across paraphrases. Do not use this prototype for unattended hiring decisions.
- The app runs on localhost and stores original documents and text in an unencrypted SQLite database. This prototype is not intended for public hosting or multi-user recruiting. The sample data and employer are fictional.

### Project files and checks

- `app.py`, `index.html`: local Python HTTP server and browser interface.
- `candidate_library.py`, `job_workspace.py`, `shortlist.py`: ingestion, saved criteria, and evidence validation and display data.
- `challenge/`: sample role (PDF and plain text), five full PDF CVs, the fixed evidence reference, and a walkthrough.
- `python -m unittest -v`: local tests for imports, the job workspace, review, Gemini errors with simulated responses, and sample references. The five-CV live run is not independently verified.

### Hide practice jobs before a demo

In **Job Workspace**, select a saved job above **Manage saved jobs**. The dropdown shows its job number and criterion count, even when titles are identical. Open **Manage saved jobs** and choose **Archive selected job**, then confirm. Archived jobs disappear from the job editor and **Match Candidates** dropdowns, but their data and checklists are preserved. Use **Restore** under Archived jobs to bring one back. No CVs are affected. If you revert to a pre-archive version of the app, it will not read the archive flags.

### Challenge submission materials

- [Lifecycle evidence pack](evidence/README.md) and [snapshot provenance](evidence/snapshot-manifest.json).
- [Original project documentation (PDF)](docs/EvidenceMatch-Project-Documentation.pdf), dated December 16, 2026. The evidence pack records subsequent submission preparation.
- [AGENTS.md](AGENTS.md) gives coding agents the project-specific constraints.
- **Ship complete.** Download **Source code (zip)** from the public [v5.3-submission release](https://github.com/gabaramneek/EvidenceMatch/releases/tag/v5.3-submission) and follow the quick start above.
- The tagged archive preserves commit `ebd4ff2` as it stood at publication. Its README still lists publication as pending. The [public repository on main](https://github.com/gabaramneek/EvidenceMatch) records this later confirmation.
- [GitHub Actions run 53147266054](https://github.com/gabaramneek/EvidenceMatch/actions/runs/53147266054) passed on January 1, 2027 for commit `8bbec85` in 14 seconds. Hosted automation verification is complete. The workflow runs on pushes, pull requests and manual dispatch without provider keys.
- The app is intended to be run locally from a release, not deployed publicly with personal CVs.
