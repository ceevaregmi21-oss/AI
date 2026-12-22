import pyaudio
import wave
import speech_recognition as sr
import threading

rate = 16000
chunk = 1024
format = pyaudio.paInt16
channels = 1
filename = input("enter desired file")
filename = filename + ".wav"
print("recording press enter to stop>")

p = pyaudio.PyAudio()
stream = p.open(format=format, channels=channels, rate=rate, input=True, frames_per_buffer=chunk)
frames= []
stop = False

def stoprecording():
    global stop
    input()
    stop = True
threading.Thread(target=stoprecording).start()

while not stop:
    frames.append(stream.read(chunk))
stream.stop_stream()
stream.close()
p.terminate()
print("Recording has stopped!")
with wave.open(filename, 'wb')as wf:
    wf.setnchannels(channels)
    wf.setsampwidth(p.get_sample_size(format))
    wf.setframerate(rate)
    wf.writeframes(b"".join(frames))

print("recording Stopped!")

recognizer = sr.Recognizer()
with sr.AudioFile(filename) as src:
    audio=recognizer.record(src)

try:
    text = recognizer.recognize_google(audio)
    print(f"trancription : {text}")

except:
    print("could not transcribe")