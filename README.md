# Hostel Mess Complaint Voice Assistant

A small Streamlit app for recording a mess complaint, transcribing it with Whisper, classifying it through OpenAI tool/function calling, saving it in SQLite, and reading a short confirmation aloud with gTTS.

## Requirements
- Python 3.10 or 3.11
- An OpenAI API key for transcription and classification
- Internet access for API calls and gTTS
- `ffmpeg` installed and available on PATH for Whisper audio decoding

## Windows setup (PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```
Add your key to `.env`, then run:
```powershell
streamlit run app.py
```

The app also accepts a typed complaint so the database and classification flow can be tried without a microphone recording. Audio uploads are processed temporarily and are not stored by the app. Complaint text, category, priority, location, and timestamp are stored in `data/complaints.db`.

## How it works
1. Streamlit receives an audio file or typed complaint.
2. `services/transcription.py` runs the open-source Whisper model locally to transcribe audio.
3. `services/classification.py` asks an OpenAI model to call the `save_mess_complaint` tool with structured fields.
4. `database.py` stores the validated result in SQLite.
5. `services/speech.py` creates an MP3 confirmation using gTTS.
6. The dashboard filters complaints by category and status.

## Configuration
Set `OPENAI_API_KEY` and optionally `OPENAI_CHAT_MODEL` in `.env`. Never commit a real API key.

## Evaluation
Use `scripts/evaluate_clips.py` with a CSV containing `audio_path,expected_category` to evaluate your own labelled recordings. The script reports accuracy from actual runs; no pre-filled score is assumed. Example CSV header is in `data/evaluation_template.csv`.

## Notes
- The model's category is checked against an allow-list before saving.
- If the API is unavailable, the app shows an actionable error instead of inserting a guessed category.
- This is a student prototype, not an emergency or safety-reporting channel.


## Project checklist

- Configuration is read from environment variables.
- Local data and secrets are excluded from version control.
