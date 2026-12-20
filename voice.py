import io
import time
import wave
import sounddevice as sd
import pyttsx3
from google.genai import types
import agent

SAMPLE_RATE = 16000
SECONDS = 5


def speak(text):
    try:
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print("(Could not speak:", e, ")")


def record(seconds=SECONDS):
    print(f"Listening for {seconds} seconds... speak now!")
    audio = sd.rec(int(seconds * SAMPLE_RATE), samplerate=SAMPLE_RATE,
                   channels=1, dtype="int16")
    sd.wait()
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(audio.tobytes())
    return buffer.getvalue()


def ask(parts):
    for attempt in range(1, 4):
        try:
            response = agent.chat.send_message(parts)
            return response.text or "Done."
        except Exception as e:
            if "503" in str(e) and attempt < 3:
                print(f"Server busy, retrying ({attempt}/3)...")
                time.sleep(8)
            else:
                return f"ERROR: {e}"


print("Voice agent ready!")
print("Press Enter to speak, or type a message. Type 'exit' to quit.")

while True:
    text = input("You (Enter = speak): ").strip()
    if text.lower() == "exit":
        break

    if text == "":
        wav = record()
        parts = [
            types.Part.from_bytes(data=wav, mime_type="audio/wav"),
            "This is my voice command. Listen carefully and do what I ask. "
            "Reply in one or two short sentences.",
        ]
    else:
        parts = text

    print("Thinking...")
    reply = ask(parts)
    print("Agent:", reply)
    if not reply.startswith("ERROR"):
        speak(reply)