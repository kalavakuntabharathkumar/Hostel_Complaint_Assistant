from io import BytesIO
from gtts import gTTS

def make_speech(text, language="en"):
    output = BytesIO()
    gTTS(text=text, lang=language, slow=False).write_to_fp(output)
    output.seek(0)
    return output.read()
