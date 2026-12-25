import os
import re
import subprocess
import winsound

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PIPER = os.path.join(BASE, "piper", "piper.exe")
VOICE = os.path.join(BASE, "piper", "voices", "en_US-lessac-medium.onnx")
OUTPUT = os.path.join(BASE, "voice_recordings", "reply.wav")

MAX_CHARS = 3000

_FENCE = re.compile(r"```.*?```", re.S)
_IMAGES = re.compile(r"!\[[^\]]*\]\([^)]*\)")
_LINKS = re.compile(r"\[([^\]]+)\]\([^)]*\)")
_INLINE_CODE = re.compile(r"`([^`]*)`")
_HTML_TAG = re.compile(r"<[^>]+>")
_MD_SYMBOLS = re.compile(r"[*_#>|~^\]+")
_EXTRA_SPACE = re.compile(r"\s{2,}")


def _strip_markdown(text):
    t = str(text)
    t = _FENCE.sub(" ", t)
    t = _IMAGES.sub(" ", t)
    t = _LINKS.sub(r"\1", t)
    t = _INLINE_CODE.sub(r"\1", t)
    t = _HTML_TAG.sub(" ", t)
    t = _MD_SYMBOLS.sub(" ", t)
    t = _EXTRA_SPACE.sub(" ", t)
    return t.strip()


def speak(text):
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)

    if not os.path.exists(PIPER):
        raise FileNotFoundError(PIPER)

    if not os.path.exists(VOICE):
        raise FileNotFoundError(VOICE)

    clean = _strip_markdown(text)[:MAX_CHARS]
    if not clean:
        return

    subprocess.run(
        [
            PIPER,
            "-m", VOICE,
            "--output_file", OUTPUT
        ],
        input=clean,
        text=True,
        check=True
    )

    winsound.PlaySound(OUTPUT, winsound.SND_FILENAME)

