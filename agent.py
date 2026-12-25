import os
import time
import ctypes
import subprocess
import webbrowser
from datetime import datetime
from urllib.parse import quote_plus
from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import ImageGrab
import rag
import random

load_dotenv()
client = genai.Client()

MODEL = "gemini-3.5-flash-lite"
NOTES_FILE = "notes.txt"
MEMORY_FILE = "memory.txt"
SCREENSHOT_DIR = "screenshots"


# ---------- TOOLS ----------
def open_website(url: str) -> str:
    """Opens a website in the user's web browser.

    Args:
        url: The website address, for example youtube.com or https://google.com
    """
    if not url.startswith("http"):
        url = "https://" + url
    webbrowser.open(url)
    return f"Opened {url}"


def search_youtube(query: str) -> str:
    """Searches YouTube for a topic and shows the results in the browser.

    Args:
        query: What to search for, for example python tutorial for beginners
    """
    webbrowser.open("https://www.youtube.com/results?search_query=" + quote_plus(query))
    return f"Searched YouTube for {query}"


def search_google(query: str) -> str:
    """Searches Google for a topic and shows the results in the browser.

    Args:
        query: What to search for, for example best AI project ideas
    """
    webbrowser.open("https://www.google.com/search?q=" + quote_plus(query))
    return f"Searched Google for {query}"


APPS = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "paint": "mspaint.exe",
    "chrome": "chrome",
    "edge": "msedge",
    "vscode": "code",
    "file explorer": "explorer.exe",
}


def open_app(app_name: str) -> str:
    """Opens an app on the laptop. Supported apps: notepad, calculator, paint,
    chrome, edge, vscode, file explorer.

    Args:
        app_name: The name of the app to open, for example notepad
    """
    name = app_name.lower().strip()
    if name not in APPS:
        return f"I can't open {app_name} yet. Supported apps: {', '.join(APPS)}"
    try:
        result = subprocess.run(
            ["cmd", "/c", "start", "", APPS[name]],
            capture_output=True, text=True,
        )
        if result.returncode != 0:
            return f"Could not open {name}. It may not be installed or may be blocked."
        return f"Opened {name}"
    except Exception as e:
        return f"Could not open {name}: {e}"


def get_time() -> str:
    """Tells the current date and time."""
    return datetime.now().strftime("%A, %d %B %Y, %I:%M %p")


class SYSTEM_POWER_STATUS(ctypes.Structure):
    _fields_ = [
        ("ACLineStatus", ctypes.c_ubyte),
        ("BatteryFlag", ctypes.c_ubyte),
        ("BatteryLifePercent", ctypes.c_ubyte),
        ("SystemStatusFlag", ctypes.c_ubyte),
        ("BatteryLifeTime", ctypes.c_ulong),
        ("BatteryFullLifeTime", ctypes.c_ulong),
    ]


def get_battery() -> str:
    """Tells the laptop's battery percentage and whether it is charging."""
    status = SYSTEM_POWER_STATUS()
    ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(status))
    if status.BatteryLifePercent == 255:
        return "Battery status is unknown."
    plugged = "plugged in" if status.ACLineStatus == 1 else "not plugged in"
    return f"Battery is at {status.BatteryLifePercent}% and the laptop is {plugged}."


def take_screenshot() -> str:
    """Takes a screenshot of the whole screen and saves it in the screenshots folder."""
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    filename = datetime.now().strftime("screenshot_%Y%m%d_%H%M%S.png")
    path = os.path.join(SCREENSHOT_DIR, filename)
    ImageGrab.grab().save(path)
    return f"Screenshot saved as {path}"


def save_note(text: str) -> str:
    """Saves a note for the user, such as a reminder, task or idea.

    Args:
        text: The note to save, for example submit assignment on Friday
    """
    time_now = datetime.now().strftime("%d %b %Y, %I:%M %p")
    with open(NOTES_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{time_now}] {text}\n")
    return "Note saved"


def show_notes() -> str:
    """Shows all the notes the user has saved before."""
    if not os.path.exists(NOTES_FILE):
        return "No notes saved yet."
    with open(NOTES_FILE, "r", encoding="utf-8") as f:
        content = f.read().strip()
    return content if content else "No notes saved yet."


def remember_fact(fact: str) -> str:
    """Saves a lasting fact about the user to long-term memory, such as their name,
    preferences, goals or habits. Use this when the user tells you something about
    themselves that should be remembered in future sessions.

    Args:
        fact: The fact to remember, for example The user's name is Kaleeshwaran
    """
    with open(MEMORY_FILE, "a", encoding="utf-8") as f:
        f.write(fact.strip() + "\n")
    return "Fact saved to long-term memory"


def load_memory() -> str:
    if not os.path.exists(MEMORY_FILE):
        return ""
    with open(MEMORY_FILE, "r", encoding="utf-8") as f:
        return f.read().strip()


def search_my_notes(question: str) -> str:
    """Searches the user's own study notes and returns the most relevant parts.
    Use this whenever the user asks about their notes, their subjects or what they studied.

    Args:
        question: The question to look up in the notes, for example how to reduce overfitting
    """
    try:
        results = rag.search_notes(question, top_k=2)
    except Exception as e:
        return f"Could not search the notes: {e}"
    if not results:
        return "No notes found. Add files to the study_notes folder."
    return "\n\n".join(f"[from {chunk['source']}] {chunk['text']}" for score, chunk in results)

def quiz_me_from_notes(topic: str = "") -> str:
    """Starts a viva or exam practice question taken from the user's own study notes.
    Use this when the user says things like quiz me, test me or ask me a question.

    Args:
        topic: Optional subject to quiz on, for example HDFS or MapReduce. Leave empty for a random question.
    """
    try:
        if topic.strip():
            chunks = [chunk for score, chunk in rag.search_notes(topic, top_k=3)]
        else:
            chunks = rag.load_chunks()
    except Exception as e:
        return f"Could not read the notes: {e}"
    if not chunks:
        return "No notes found. Add files to the study_notes folder."
    chunk = random.choice(chunks)
    return (
        "QUIZ RULES: Choose exactly ONE question from the notes below and ask the user "
        "only that question. Do NOT reveal the answer yet. Wait for the user's reply. "
        "When they answer, say whether they were right, give the correct answer from the "
        "notes in one short sentence, and offer another question.\n\n"
        "NOTES:\n" + chunk["text"]
    )

# ---------- AGENT ----------
memory_text = load_memory()

instruction = (
    "You are my personal laptop assistant. Use your tools when I ask you to do something. "
    "Keep answers short. When I tell you a lasting fact about myself (name, preferences, goals), "
    "call remember_fact. Never say you did something unless you actually called a tool."
)
if memory_text:
    instruction += "\n\nWhat you already know about the user:\n" + memory_text

TOOLS = [
    open_website, search_youtube, search_google, open_app,
    get_time, get_battery, take_screenshot,
    save_note, show_notes, remember_fact,
    search_my_notes, quiz_me_from_notes,
]

chat = client.chats.create(
    model=MODEL,
    config=types.GenerateContentConfig(
        system_instruction=instruction,
        tools=TOOLS,
    ),
)

def main():
    print("Agent ready! Type 'exit' to quit.")

    while True:
        user_input = input("You: ")
        if user_input.lower() == "exit":
            break
        print("Thinking...")
        for attempt in range(1, 4):
            try:
                response = chat.send_message(user_input)
                print("Agent:", response.text)
                break
            except Exception as e:
                if "503" in str(e) and attempt < 3:
                    print(f"Server busy, retrying ({attempt}/3)...")
                    time.sleep(8)
                else:
                    print("ERROR:", e)
                    break


if __name__ == "__main__":
    main()