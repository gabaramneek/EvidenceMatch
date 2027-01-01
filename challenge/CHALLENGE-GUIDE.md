# EvidenceMatch challenge guide

## What to show in 90 seconds

1. Open **Match Candidates → Run challenge demo**. The result appears on the same screen. Point out that this is a prewritten reference run over five full fictional CVs, not live AI.
2. Expand **Dev Mehra**. The simple keyword baseline finds **4 of 4** phrases, but the work history mainly shows planning and processing another analyst's reports. The certification line is a preparation course and explicitly says no certification was awarded.
3. Expand **Nisha Rao**. The baseline finds **2 of 4** phrases. She never needs to say “rotating equipment maintenance” or “vibration analysis”: the CV explains how she used FFT spectra and acceleration readings to diagnose a bearing fault on a pump. The CV also shows the required experience and states the required certification. SAP PM is preferred, so using Maximo does not block the shortlist.
4. Show how **Load challenge job** fills only the title and description. Approve sending the job text, click **Suggest checklist**, and let the judges see Gemini populate the empty checklist. Confirm the criteria, then select and review the saved fictional CVs. Manual entry is a fallback. If Gemini is available, show the live workflow separately from the offline reference demo.

## Reference results

| Candidate | Exact phrases | Reference lane | Why |
|---|---:|---|---|
| Dev Mehra | 4/4 | Needs review | Keywords and planning experience, but direct diagnosis and qualifying hands-on tenure need clarification; preparation course is not the mandatory credential. |
| Nisha Rao | 2/4 | Suggested shortlist | Direct pump diagnosis and qualifying field experience in different language; degree and credential stated. SAP PM is preferred only. |
| Kabir Shah | 4/4 | Suggested shortlist | Conventional title and wording backed by specific measurements, diagnosis, qualifying tenure and a stated credential. |
| Aditi Kulkarni | 2/4 | Needs review | Strong diagnosis and tenure; training does not establish Category II certification. |
| Rohan Das | 3/4 | Needs review | A credential is listed and fan diagnosis is specific, but required pump or turbine work is not shown. |

The simple baseline checks, case-insensitively, whether the extracted PDF text contains “mechanical engineering,” “rotating equipment maintenance,” “vibration analysis,” and “ISO 18436-2 Category II.” Each phrase counts once. Its only purpose is to demonstrate the difference between a phrase hit and evidence. It is not a representation of all commercial ATS systems, and the five cases are illustrative, not a statistically meaningful evaluation.

## Verify or extend the demo

- Compare each of the 30 item/CV pairs with the reference labels in `reference.json`. Record misses, falsely demonstrated criteria, unsupported quotes, and unassessed CVs separately. Do not count a provider failure as a mismatch. Don't claim accuracy figures without a full recorded run.
- Rephrase a strong passage without changing its meaning or reorder the same CV bullets. Check whether the assessment remains stable.
- Try reclassifying Category II from Required to Preferred in the **live** checklist and predict that Aditi can qualify if every other required item is demonstrated. The fixed offline reference does not change when you edit a live checklist.
- The independent three-CV demo under **Earlier sample demos** still illustrates scan handling and the effect of adding certification as a must-have.
- Verify credentials separately before real hiring decisions. The required certification in this fictional role is a design choice, not a claim that every rotating-equipment vacancy requires it. [ISO 18436-2 describes vibration condition-monitoring qualifications](https://www.iso.org/standard/50447.html).

## Files to share

- `Rotating-Equipment-Engineer.pdf`: market-style posting for a fictional employer.
- `Rotating-Equipment-Engineer.txt`: plain-text copy for the job-description field.
- `cvs/`: five complete readable PDFs with profile summaries, work experience, education, qualifications, and skills. Names, employers, schools, and appointments are fictional; the contact addresses are non-deliverable.
