import uuid
import os
from gtts import gTTS
from django.conf import settings
from pydub import AudioSegment
from pydub.silence import split_on_silence
from .tts_utils import clean_text_for_tts


def text_to_voice(text: str, lang: str = "en") -> str:
    """
    Clean professional TTS:
    - remove markdown stars (**)
    - remove emojis
    - normalize volume
    """

    voice_dir = os.path.join(settings.MEDIA_ROOT, "voice")
    os.makedirs(voice_dir, exist_ok=True)

    # 🔥 CLEAN TEXT FIRST
    clean_text = clean_text_for_tts(text)

    raw_filename = f"{uuid.uuid4()}_raw.mp3"
    final_filename = f"{uuid.uuid4()}.mp3"

    raw_path = os.path.join(voice_dir, raw_filename)
    final_path = os.path.join(voice_dir, final_filename)

    # 1️⃣ Generate raw voice
    tts = gTTS(text=clean_text, lang=lang, slow=False)
    tts.save(raw_path)

    # 2️⃣ Load audio
    audio = AudioSegment.from_file(raw_path, format="mp3")

    # 3️⃣ Remove long silences
    chunks = split_on_silence(
        audio,
        min_silence_len=350,
        silence_thresh=-40
    )

    cleaned_audio = sum(chunks) if chunks else audio

    # 4️⃣ Normalize volume
    cleaned_audio = cleaned_audio.normalize()

    # 5️⃣ Export final voice
    cleaned_audio.export(
        final_path,
        format="mp3",
        bitrate="128k"
    )

    # 6️⃣ Remove raw
    os.remove(raw_path)

    return f"media/voice/{final_filename}"
