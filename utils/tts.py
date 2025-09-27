from gtts import gTTS
from io import BytesIO

def text_to_speech(text, lang="en"):
    """
    Converts text to speech and returns it as a BytesIO object.
    Supported languages: 'en' (English), 'hi' (Hindi), 'mr' (Marathi)
    """
    try:
        tts = gTTS(text, lang=lang)
        audio_bytes = BytesIO()
        tts.write_to_fp(audio_bytes)
        audio_bytes.seek(0)
        return audio_bytes
    except Exception as e:
        return None
