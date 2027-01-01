# EvidenceMatch
A local recruitment-review prototype for the coding challenge. It maps evidence in up to two redacted CVs to the requirements in a recruiter’s job description. It advises a human reviewer; it never rejects or contacts a candidate.

## Try it
1. Install Python 3.10 or later. Unzip the project and open a terminal in the unzipped project folder.
2. Run `python app.py` (on some Windows systems, `py app.py`).
3. Open http://localhost:8000. The fictional rotating-equipment case is loaded automatically and needs no API key.
4. For live mode, start the server with an OpenAI API key in the `OPENAI_API_KEY` environment variable. On PowerShell, set `$env:OPENAI_API_KEY = "your-key"` in your own terminal, then run `py app.py`; on macOS/Linux, set `export OPENAI_API_KEY="your-key"` then run `python3 app.py`. Do not put keys in files, screenshots, Git or shared chat. Optional: set `OPENAI_MODEL` to an accessible Responses API model that supports JSON mode.
5. Paste redacted CV text or upload plain text; PDF/DOCX parsing is not included yet. Tick the permission box before running live analysis. Use fictional or authorized, redacted inputs. Provider processing and charges apply in live mode.

## What judges should see
- Both fictional CVs use “vibration analysis.” Candidate A lists it vaguely. Candidate B describes diagnosing a bearing fault from pump readings without using the target job title. The demo separates a claim from job-relevant evidence.
- A generic course or relevant hands-on work does not prove the exact certification in the job description. A preferred CMMS requirement is not a mandatory gate.
- Live mode can compare trusted syllabus excerpts supplied by the reviewer. It does not fetch or independently validate issuer pages or verify credentials.
- The built-in report is a fixed sample, not a live AI output. With a configured API key, the app sends the supplied text to the model and validates quoted passages before rendering the AI result. It keeps no local candidate records and does not pass candidate display names to the model, but names inside pasted text still need to be redacted.

## Architecture
Buildless browser UI, Python standard-library HTTP server bound to loopback, optional OpenAI Responses API backend. Live mode checks request size, requires explicit authorization in the form, treats CV/JD text as untrusted, and checks exact quoted passages against the original documents. Exact quote checks reduce fabricated evidence; they do not establish that a quote actually proves the requirement. Human review remains necessary.

## Evaluation to include in the submission
Make a small synthetic set covering equivalent wording, keyword stuffing, vague but relevant work, irrelevant work, exact credentials, related training, and required versus preferred conditions. Have a reviewer label each requirement/CV pair before seeing the results. Compare against a baseline that marks a requirement as matched if its target phrase occurs anywhere in the CV. Report missed real matches, false matches, and unsupported quotes for each method. Swap CV order and paraphrase equivalent evidence to check that wording or placement does not change the result. No measured accuracy claim is made for this prototype.
 
Run `python -m unittest -v` for local tests. The mocked model test verifies integration logic without spending API credits or transmitting documents.
