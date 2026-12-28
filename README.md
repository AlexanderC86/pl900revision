# PL-900 Interactive Revision Hub

A browser-based PL-900 revision guide built with Streamlit, using original study material aligned to the objectives dated 18 December 2026.

## Features
- Study notes across five topic groups
- 44 flashcards with learnt/review-again controls
- 166 practice questions: 34 applied questions and 132 concept-recognition drills
- Practice mode with instant feedback and mock exams with results at the end
- Session-based progress tracking, with JSON download and restore

## Run locally
Install Python, then from the folder containing these files run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Publish online
1. Upload `app.py`, `requirements.txt`, `pl900_cards.py`, `pl900_mcq_bank_2026.py`, and `pl900_notes_2026.py` to the **root** of your GitHub repository. Replace the existing README with this one. Keep the original `pl900_unified_2026.py` only if you also want the desktop version.
2. Commit the changes.
3. Visit https://share.streamlit.io/ and sign in with GitHub.
4. Select **Create app**, choose your repository and branch, set the main file path to `app.py`, and deploy.
5. Open the generated app link and test the notes, flashcards and a short quiz. Add that link to this README.

## Progress and limitations
Progress is stored only for the current browser session, not in a database. Download the JSON progress file and restore it on a later visit if needed. Other visitors have separate sessions. A full browser refresh or inactive-session reset may lose unsaved progress.

The 132 concept-recognition questions intentionally repeat 44 concepts in three forms and are not 132 unique scenarios. This independent learning aid is not an official Microsoft examination or a substitute for Microsoft Learn.

Official study guide: https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/pl-900
