import requests
import tempfile
import os
import whisper


model = whisper.load_model("base")


def voice_to_text(media_url: str, auth: tuple) -> str:
    print("🔗 TWILIO MEDIA URL:", media_url)

    response = requests.get(
        media_url,
        auth=auth,
        stream=True,
        timeout=30,
    )

    print("📥 DOWNLOAD STATUS:", response.status_code)
    print("📦 CONTENT-TYPE:", response.headers.get("Content-Type"))

    if response.status_code != 200:
        raise RuntimeError(
            f"Failed to download Twilio audio (status={response.status_code})"
        )

    content_type = response.headers.get("Content-Type", "").lower()

  
    if "ogg" in content_type:
        suffix = ".ogg"
    elif "mp3" in content_type or "mpeg" in content_type:
        suffix = ".mp3"
    else:
        suffix = ".ogg"  # Twilio default fallback


    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as f:
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
        audio_path = f.name

    file_size = os.path.getsize(audio_path)
    print(" AUDIO SAVED:", audio_path)
    print(" FILE SIZE:", file_size)

    if file_size < 1000:
        os.remove(audio_path)
        raise RuntimeError("Downloaded audio file is empty or corrupted")

    try:
       
        print(" WHISPER TRANSCRIBING...")
        result = model.transcribe(audio_path)

        text = (result.get("text") or "").strip()
        print("TRANSCRIBED TEXT:", text)

        if not text:
            raise RuntimeError("Whisper returned empty transcription")

        return text

    except Exception as e:
        raise RuntimeError(f"Speech-to-text failed: {e}")

    finally:

        if os.path.exists(audio_path):
            os.remove(audio_path)
            print("🧹 TEMP AUDIO FILE REMOVED")
