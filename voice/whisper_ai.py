import shutil
import whisper

print("Loading Whisper...")
print("FFmpeg:", shutil.which("ffmpeg"))

model = whisper.load_model("base")

print("Whisper Ready")


def transcribe(audio_path):
    print("Audio:", audio_path)

    result = model.transcribe(
        audio_path,
        fp16=False
    )

    return result["text"]