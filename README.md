# EvidenceMatch v4.1 · Candidate Shortlist & Review
A local recruitment-review prototype for the coding challenge. It maps evidence in up to two redacted CVs to the requirements in a recruiter’s job description. It advises a human reviewer; it never rejects or contacts a candidate.

## Try it
1. Install Python 3.10 or later. Unzip the project and open a terminal in the unzipped project folder.
2. Install PDF support with `py -m pip install -r requirements.txt` on Windows (or `python3 -m pip install -r requirements.txt` on macOS/Linux). A virtual environment is recommended. Then run `py app.py` on Windows or `python3 app.py` on macOS/Linux.
3. Open http://localhost:8000. The fictional rotating-equipment case is loaded automatically and needs no API key.
4. Try **Candidate Library → Choose CV files** with the three files in `samples/`. The text-based PDF and DOCX should show **Ready**; the image-only PDF should show **Needs review**. Reimport one file to try duplicate detection. Stop and restart the app to verify the records persist.
5. For live mode in the original matching demo, start the server with an OpenAI API key in the `OPENAI_API_KEY` environment variable. On PowerShell, set `$env:OPENAI_API_KEY = "your-key"` in your own terminal, then run `py app.py`; on macOS/Linux, set `export OPENAI_API_KEY="your-key"` then run `python3 app.py`. Do not put keys in files, screenshots, Git or shared chat. Optional: set `OPENAI_MODEL` to an accessible Responses API model that supports JSON mode.
6. In the original matching demo, paste redacted CV text or upload plain text; The matching form does not yet use the saved candidate library. Tick the permission box before running live analysis. Use fictional or authorized, redacted inputs. Provider processing and charges apply in live mode.

## Candidate library (stage 1)
- Upload up to 10 PDF or .docx CVs per batch, 5 MiB per file. Legacy .doc files and OCR are not supported. PDFs with no readable text, missing text on some pages, or password protection go to **Needs review**.
- The local SQLite file, `data/candidates.sqlite3`, retains originals, extracted text and review status. Identical bytes are detected by checksum; a revised CV is a new record. You can preview the text, download the original, or remove a record.
- This prototype is for a single trusted computer, not shared hosting. The database is not encrypted by the app. Use fictional CVs for the demo; don't put the database in a ZIP, public repo, or shared folder with real applicant data.
- Stage 2 is the recruiter job workspace (confirm required vs. preferred qualifications). Stage 3 evaluates the saved pool and shows an evidence-linked shortlist and Needs review queue. The final challenge demo targets about 20 fictional CVs.

## What judges should see
- Both fictional CVs use “vibration analysis.” Candidate A lists it vaguely. Candidate B describes diagnosing a bearing fault from pump readings without using the target job title. The demo separates a claim from job-relevant evidence.
- A generic course or relevant hands-on work does not prove the exact certification in the job description. A preferred CMMS requirement is not a mandatory gate.
- Live mode can compare trusted syllabus excerpts supplied by the reviewer. It does not fetch or independently validate issuer pages or verify credentials.
- The built-in report is a fixed sample, not a live AI output. With a configured API key, the app sends the supplied text to the model and validates quoted passages before rendering the AI result. Matching does not save its input to the library or pass candidate display names to the model. Names inside pasted text still need to be redacted. Uploads to the separate library are saved locally and do not call the AI provider.

## Architecture
Buildless browser UI, Python standard-library HTTP server bound to loopback, optional OpenAI Responses API backend. Live mode checks request size, requires explicit authorization in the form, treats CV/JD text as untrusted, and checks exact quoted passages against the original documents. Exact quote checks reduce fabricated evidence; they do not establish that a quote actually proves the requirement. Human review remains necessary.

## Evaluation to include in the submission
Make a small synthetic set covering equivalent wording, keyword stuffing, vague but relevant work, irrelevant work, exact credentials, related training, and required versus preferred conditions. Have a reviewer label each requirement/CV pair before seeing the results. Compare against a baseline that marks a requirement as matched if its target phrase occurs anywhere in the CV. Report missed real matches, false matches, and unsupported quotes for each method. Swap CV order and paraphrase equivalent evidence to check that wording or placement does not change the result. No measured accuracy claim is made for this prototype.
 
Run `python -m unittest -v` for local tests. Tests cover the unchanged matcher, bulk PDF/DOCX import, scan handling, persistence across restart, byte-for-byte original download, duplicates, and removal. The mocked model test does not spend API credits or transmit documents.

## Job Workspace (stage 2)

Stage 2 adds a **Job Workspace** alongside the Candidate Library and original matching demo. The Stage 3 section below explains how to review saved CVs.

1. If upgrading, stop the old server with Ctrl+C. Extract this ZIP into the same application folder and replace the app files. **Keep your existing `data` folder**. It contains the database used by both versions. A fresh folder starts with an empty library.
2. Start the app as above. Under **Job Workspace**, choose **Load fictional example** or enter a job title and description.
3. Without an API key, choose **Add criterion manually** and label it Required or Preferred. You can save incomplete work as a draft. Before confirming, resolve any Unclear items; no CVs are scored in Stage 2.
4. For Gemini suggestions, create an API key in [Google AI Studio](https://aistudio.google.com/apikey). Enter it locally before starting the server. In PowerShell:

   ```powershell
   $env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'Paste Gemini API key' -AsSecureString)).Password
   py app.py
   ```

   On macOS/Linux with Bash: `read -rs GEMINI_API_KEY; export GEMINI_API_KEY`, then `python3 app.py`. The default model is `gemini-3.5-flash-lite`; `GEMINI_MODEL` can override it. Do not share the key or commit it to source control.
5. Tick permission to send the **job description** to Google, choose **Suggest checklist**, and review the wording, classification, and quotes. Then choose **Confirm checklist**. Use fictional or public descriptions for the free-tier demo. No candidate documents are sent to Gemini, and keys are not stored in the database.

Gemini requests and responses are tested with mocks; a live Google request requires your own eligible API key and was not run. If quota, access, or model issues occur, save the checklist manually.

## Candidate Shortlist & Review (stage 3)

1. Upgrade in the same application folder: stop with Ctrl+C, extract this ZIP over the previous **app files**, and **keep the existing `data` folder**. No new dependencies. Start with `py app.py` in the same PowerShell window, then refresh http://localhost:8000.
2. Under **Candidate Shortlist & Review**, click **Run offline demo**. Sample A is suggested for review on the shortlist; vague Sample B and the image-only Sample C appear in **Needs review**. Expand a candidate to see the exact evidence. Click **Try with mandatory certification** to see how adding a must-have changes the result. The fictional demo requires no key and doesn't modify your saved CVs or jobs.
3. For a live test, keep your Gemini key in the same PowerShell window (see Stage 2). Select your saved confirmed job. Select the fictional CVs, approve sending their text and checklist to Gemini, then click **Review selected CVs**. You can run up to 20 readable CVs per batch, one at a time. Unreadable scans are listed for review without being sent.
4. Use fictional CVs for the challenge. Live review sends extracted text as stored (the app cannot redact it for you), plus the confirmed checklist and its source quotes. It excludes filenames, original files, and the full job description. API quotas and provider processing apply. Job and CV records still stay in the existing local database; this release does not save review results after refresh.

The **suggested shortlist** requires at least one Required item and direct quoted evidence for all Required items. Missing preferred items do not block it. Weak evidence, unsupported quotes, and scans go to **Needs review**. This prototype does not reject anyone or verify whether a claim is true. Tests exercise the Gemini request with a simulated response, not a billable live call.

### Gemini errors in v4.1

The live review retries selected temporary service or connection errors up to twice. Limits and persistent request or service failures can stop the batch. Expand a failed CV row to see the status code, where available; the app does not display the raw provider message. Only successfully assessed CVs are counted as assessed. The no-key demo still works.
