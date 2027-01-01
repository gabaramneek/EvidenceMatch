# Targeted code and release review | January 1, 2027

Reviewed the restored main branch at `16c0fd9`. The earlier preparation commit already included the guide, ignore rules, agent instructions and CI workflow. This review changed documentation and test evidence only.

## Findings and dispositions

| Area | Observation | Action or remaining limit |
|---|---|---|
| Windows startup | The documented `py --version` returned "No installed Python found!" here. `python --version` returned 3.14.9 and the pinned pypdf was installed. | Added the working interpreter alternative to the [README](../README.md). Python 3.12 remains the CI target. |
| Provider disclosure | The README described Gemini but omitted the separate advanced OpenAI flow. In app.py, POST /match checks permission before sending job text, pasted CVs and issuer notes. | Documented this path and its key separately. Use fictional data and leave keys unset for the demo. |
| Main workflow | POST /jobs/suggest checks send_description. shortlist.assess checks revision, readability and permission. ask_gemini sends checklist fields and extracted text. | Tests cover consent and simulated requests. Text may contain identifiers. No automatic redaction guarantee. |
| Evidence handling | shortlist.validate checks criterion coverage and downgrades unsupported quotes. challenge_demo loads the fixed labels and extracts the packaged PDFs. | Offline tests cover fabricated quotes, incomplete results and provider errors. Exact text alone cannot establish a claim's truth. |
| Local storage | app.py binds to 127.0.0.1. Original files and extracted text persist in local unencrypted SQLite storage. | Keep the server local. Publish only the source and fictional fixtures. |
| PDF parsing | pypdf emitted startxref warnings and recovered during passing tests. | Retained the original files and warnings. Consider re-exporting affected fixtures in a later version and comparing extracted passages before replacing them. |

## Release and confidentiality checks

- Checked the tracked file inventory and historical paths. No working database, data directory, environment file or key file appeared. The five challenge CVs identify themselves as fictional and use example.invalid addresses. The job labels its employer fictional. Checked the sample PDF and DOCX text and rendered the image-only sample.
- Scanned 66 Git blobs, including extracted PDF text and DOCX XML, for common provider tokens and private-key markers. No matching secrets were found. The author credit remains in the project PDF. Pattern scans cannot certify ownership or rule out every sensitive detail. The entrant should confirm the material is theirs to publish.
- The original ZIP matched all 33 tracked files at the restored commit. The refreshed ZIP includes the updated documentation and test transcript. The Git bundle remains separate.

## Future improvements

Add a browser test for the complete four-tab demo and a release check for PDF readability. Consider explicit provider names beside the advanced consent control. Evaluate retention controls and access protection before considering real CVs. No OCR or complete live five-CV verification was added. See [session scope](codex-session.md).
