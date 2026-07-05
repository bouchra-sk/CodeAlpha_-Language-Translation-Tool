
import base64

import requests
import streamlit as st

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Language Translation Tool", page_icon="🌐", layout="centered")

st.title("🌐 Language Translation Tool")
st.caption("Task 1 — Portfolio Project | FastAPI + deep-translator + Streamlit")


# --------------------------------------------------------------------------- #
# Load supported languages (cached so we don't hit the API on every rerun)
# --------------------------------------------------------------------------- #
@st.cache_data(ttl=3600)
def load_languages():
    try:
        resp = requests.get(f"{API_URL}/languages", timeout=10)
        resp.raise_for_status()
        return resp.json()["languages"]  # {"english": "en", "french": "fr", ...}
    except Exception as e:
        st.error(f"Could not load language list from backend: {e}")
        return {}


languages = load_languages()
language_names = sorted(languages.keys()) if languages else []
display_names = [name.title() for name in language_names]

# --------------------------------------------------------------------------- #
# UI - input controls
# --------------------------------------------------------------------------- #
col1, col2 = st.columns(2)

with col1:
    source_display = st.selectbox(
        "Source language",
        options=["Auto-detect"] + display_names,
        index=0,
    )

with col2:
    default_target_index = display_names.index("English") if "English" in display_names else 0
    target_display = st.selectbox(
        "Target language",
        options=display_names,
        index=default_target_index,
    )

input_text = st.text_area("Enter text to translate", height=150, placeholder="Type or paste text here...")

enable_tts = st.checkbox("🔊 Also generate audio (text-to-speech)", value=False)

translate_clicked = st.button("Translate", type="primary", use_container_width=True)

# --------------------------------------------------------------------------- #
# Handle translation
# --------------------------------------------------------------------------- #
if translate_clicked:
    if not input_text.strip():
        st.warning("Please enter some text to translate.")
    else:
        source_code = "auto" if source_display == "Auto-detect" else languages[source_display.lower()]
        target_code = languages[target_display.lower()]

        with st.spinner("Translating..."):
            try:
                resp = requests.post(
                    f"{API_URL}/translate",
                    json={
                        "text": input_text,
                        "source_lang": source_code,
                        "target_lang": target_code,
                    },
                    timeout=15,
                )
                resp.raise_for_status()
                data = resp.json()
                translated_text = data["translated_text"]

                st.subheader("Translated Text")
                st.text_area("Result", value=translated_text, height=150, key="result_box")

                # Simple "copy" helper: show it in a code block too, which has a built-in copy icon
                st.code(translated_text, language=None)

                if enable_tts:
                    with st.spinner("Generating audio..."):
                        tts_resp = requests.post(
                            f"{API_URL}/tts",
                            json={"text": translated_text, "lang": target_code},
                            timeout=15,
                        )
                        tts_resp.raise_for_status()
                        audio_b64 = tts_resp.json()["audio_base64"]
                        audio_bytes = base64.b64decode(audio_b64)
                        st.audio(audio_bytes, format="audio/mp3")

            except requests.exceptions.ConnectionError:
                st.error(
                    "Could not connect to the backend API. "
                    "Make sure it's running: `uvicorn backend.main:app --reload --port 8000`"
                )
            except requests.exceptions.HTTPError as e:
                st.error(f"Backend error: {e.response.json().get('detail', str(e))}")
            except Exception as e:
                st.error(f"Unexpected error: {e}")

st.divider()
st.caption("Built with FastAPI (backend) and Streamlit (frontend) · Translation engine: Google Translate via deep-translator")