import os

import sounddevice as sd
from scipy.io.wavfile import write

RATE = 16000
CHANNELS = 1

# Absolute path so recordings never depend on the current working directory.
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE, "voice_recordings")

os.makedirs(OUTPUT_DIR, exist_ok=True)


def record(seconds=5):
    filename = os.path.join(OUTPUT_DIR, "input.wav")

    print("Recording...")

    audio = sd.rec(
        int(seconds * RATE),
        samplerate=RATE,
        channels=CHANNELS,
        dtype="int16"
    )

    sd.wait()

    write(filename, RATE, audio)

    print("Saved:", filename)

    return filename

