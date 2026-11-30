import os
import subprocess
import wave
from IPython.display import display, Audio

with wave.open("silencio.wav", "w") as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(8000)
    f.writeframes(b"\x00" * 16000)

display(Audio("silencio.wav", autoplay=True))
subprocess.run(["pip", "install", "-q", "-r", "requirements.txt"])
subprocess.run(["apt-get", "-qq", "install", "-y", "ffmpeg"])
subprocess.run(["python", "app.py"])
