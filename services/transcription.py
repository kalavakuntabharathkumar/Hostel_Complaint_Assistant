import whisper

_model = None

def transcribe_audio(audio_path, model_name="base"):
    """Transcribe an audio file locally with OpenAI Whisper."""
    global _model
    if _model is None:
        _model = whisper.load_model(model_name)
    result = _model.transcribe(audio_path, fp16=False)
    text = result.get("text", "").strip()
    if not text:
        raise ValueError("Whisper did not detect any speech")
    return text
