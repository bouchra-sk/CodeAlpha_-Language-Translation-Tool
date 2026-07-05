
import base64
import io
import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from deep_translator import GoogleTranslator
from gtts import gTTS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("translator")

app = FastAPI(
    title="Language Translation Tool API",
    description="Translate text between languages and optionally get audio playback.",
    version="1.0.0",
)

# Allow the Streamlit frontend (running on a different port) to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------------------------------- #
# Schemas
# --------------------------------------------------------------------------- #
class TranslateRequest(BaseModel):
    text: str
    source_lang: str = "auto"   # "auto" lets deep-translator detect the source language
    target_lang: str = "en"


class TranslateResponse(BaseModel):
    original_text: str
    translated_text: str
    source_lang: str
    target_lang: str


class TTSRequest(BaseModel):
    text: str
    lang: str = "en"


class TTSResponse(BaseModel):
    audio_base64: str
    format: str = "mp3"


# --------------------------------------------------------------------------- #
# Routes
# --------------------------------------------------------------------------- #
@app.get("/")
def root():
    return {"status": "ok", "service": "Language Translation Tool API"}


@app.get("/languages")
def get_languages():
    """
    Returns the supported languages as a dict of {language_name: language_code}.
    Sourced directly from deep-translator's Google Translate language list.
    """
    try:
        languages = GoogleTranslator().get_supported_languages(as_dict=True)
        return {"count": len(languages), "languages": languages}
    except Exception as exc:
        logger.exception("Failed to fetch language list")
        raise HTTPException(status_code=500, detail=f"Could not fetch languages: {exc}")


@app.post("/translate", response_model=TranslateResponse)
def translate_text(payload: TranslateRequest):
    """
    Translates `text` from `source_lang` to `target_lang`.
    `source_lang="auto"` will auto-detect the input language.
    """
    if not payload.text.strip():
        raise HTTPException(status_code=400, detail="Text to translate cannot be empty.")

    try:
        translator = GoogleTranslator(source=payload.source_lang, target=payload.target_lang)
        result = translator.translate(payload.text)
    except Exception as exc:
        logger.exception("Translation failed")
        raise HTTPException(status_code=502, detail=f"Translation service error: {exc}")

    return TranslateResponse(
        original_text=payload.text,
        translated_text=result,
        source_lang=payload.source_lang,
        target_lang=payload.target_lang,
    )


@app.post("/tts", response_model=TTSResponse)
def text_to_speech(payload: TTSRequest):
    """
    Converts `text` into speech audio using gTTS, returned as a base64-encoded MP3.
    The frontend decodes this and plays it directly (st.audio).
    """
    if not payload.text.strip():
        raise HTTPException(status_code=400, detail="Text for speech cannot be empty.")

    try:
        tts = gTTS(text=payload.text, lang=payload.lang)
        buffer = io.BytesIO()
        tts.write_to_fp(buffer)
        buffer.seek(0)
        audio_b64 = base64.b64encode(buffer.read()).decode("utf-8")
    except Exception as exc:
        logger.exception("TTS generation failed")
        raise HTTPException(status_code=502, detail=f"Text-to-speech error: {exc}")

    return TTSResponse(audio_base64=audio_b64)