import os
import sys
import subprocess
packages = ["numpy", "onnxruntime", "soundfile", "sounddevice",
            "phonemizer", "espeakng-loader"]

subprocess.run([sys.executable, "-m", "pip", "install", "-q", *packages])
import numpy as np
import soundfile as sf
import sounddevice as sd
import onnxruntime as ort
import json, re, urllib.request, zipfile
from phonemizer.backend import EspeakBackend
from phonemizer.backend.espeak.wrapper import EspeakWrapper
import espeakng_loader

# Download model
MODEL = "models/kitten-tts-micro"
URL = "https://codingal.s3.ap-south-1.amazonaws.com/media/blackops/lesson-plan-assets/M6_model_kitten-tts-micro-ee18.zip"

if not os.path.exists(MODEL + "/config.json"):
    os.makedirs("models", exist_ok=True)
    zipfile.ZipFile(urllib.request.urlretrieve(URL)[0]).extractall("models")

# Load model
EspeakWrapper.set_library(espeakng_loader.get_library_path())
EspeakWrapper.set_data_path(espeakng_loader.get_data_path())

phonemes = EspeakBackend(language="en-us", preserve_punctuation=True, with_stress=True)

symbols = "$;:,.!?¡¿—…\"«» ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzɑɐɒæɓʙβɔɕçɗɖðʤəɘɚɛɜɝɞɟʄɡɠɢʛɦɧħɥʜɨɪʝɭɬɫɮʟɱɯɰŋɳɲɴøɵɸθœɶʘɹɺɾɻʀʁɽʂʃʈʧʉʊʋⱱʌɣɤʍχʎʏʑʐʒʔʡʕʢǀǁǂǃˈˌːˑʼʴʰʱʲʷˠˤ˞↓↑→↗↘'̩'ᵻ"
tokens = {s: i for i, s in enumerate(symbols)}

config = json.load(open(MODEL + "/config.json"))
voices = np.load(MODEL + "/voices.npz")
model = ort.InferenceSession(MODEL + "/" + config["model_file"])

# Convert text into speech
def speak(sentence, voice, speed):
    text = phonemes.phonemize([sentence])[0]
    ids = [0] + [tokens[s] for s in text if s in tokens] + [0]
    style = voices[config["voice_aliases"][voice]][min(len(sentence), 399)][None]
    audio, lengths = model.run(None, {
        "input_ids": np.array([ids], dtype=np.int64),
        "style": style,
        "speed": np.array([speed], dtype=np.float32)
    })
    return np.asarray(audio).squeeze()
# Get user input
story = input("Enter your story: ").strip()
if not story:
    print("Please enter a story!")
    sys.exit()

print("Available voices:", list(config["voice_aliases"]))
voice = input("Choose voice (Enter for Luna): ").strip().title() or "Luna"
if voice not in config["voice_aliases"]:
    voice = "Luna"
speed = input("Speed (slow/normal/fast): ").lower()
speed = {"slow": 0.8, "normal": 1.0, "fast": 1.3}.get(speed, 1.0)
# Generate audiobook
audio_parts = []
for sentence in re.split(r"(?<=[.!?])\s+", story):
    if sentence.strip():
        wave = speak(sentence, voice, speed)
        audio_parts.append(wave)
        audio_parts.append(np.zeros(9600, dtype=np.float32))

final_audio = np.concatenate(audio_parts)
# Save and play
filename = os.path.abspath("my_audiobook.wav")
sf.write(filename, final_audio, 24000)
print("Audiobook saved:", filename)
sd.play(final_audio, 24000)
sd.wait()
print("Audiobook finished!")