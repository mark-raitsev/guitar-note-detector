import sounddevice as sd
import numpy as np
import os
from scipy.io.wavfile import write

fs = 44100
os.makedirs("note_recordings", exist_ok=True)
name=input("write file name")
print("recording")
audio = sd.rec(int(5 * fs), samplerate=fs, channels=1, dtype='float32')
sd.wait()
audio = audio.flatten()
print("max:", np.max(np.abs(audio)))
write(f"note_recordings/{name}.wav", fs, audio)