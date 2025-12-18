import platform
import subprocess
import webbrowser
import speech_recognition as sr
import pyttsx3
from openai import OpenAI
import time
import os

# ---------------- OpenAI Setup ---------------- #
API_KEY = "sk-your-new-key-here"  # 🔑 Replace with your key
client = OpenAI(api_key=API_KEY)

# ---------------- Voice Setup ---------------- #
engine = pyttsx3.init()
engine.setProperty("rate", 170)
engine.setProperty("volume", 1.0)

def speak(text: str):
    print(f"🤖 Omega: {text}")
    engine.say(text)
    engine.runAndWait()

# ---------------- Speech Recognition ---------------- #
recognizer = sr.Recognizer()
mic = sr.Microphone()

def listen(timeout=4, phrase_time=6) -> str:
    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        print("🎤 Listening...")
        try:
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time)
            text = recognizer.recognize_google(audio)
            return text.lower()
        except (sr.WaitTimeoutError, sr.UnknownValueError):
            return ""
        except sr.RequestError:
            return "Error: Speech Recognition service unavailable."

# ---------------- OpenAI Chat ---------------- #
def ask_openai(question: str) -> str:
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": question}]
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return "⚠️ OpenAI API error or quota exceeded."

# ---------------- System Commands ---------------- #
def system_command(cmd: str) -> bool:
    """Execute system commands and apps"""
    # Shutdown / Restart / Exit
    if "shutdown" in cmd:
        speak("Shutting down the system.")
        if platform.system() == "Windows":
            subprocess.call("shutdown /s /t 1", shell=True)
        else:
            subprocess.call("shutdown now", shell=True)
        return True
    if "restart" in cmd:
        speak("Restarting the system.")
        if platform.system() == "Windows":
            subprocess.call("shutdown /r /t 1", shell=True)
        else:
            subprocess.call("reboot", shell=True)
        return True
    if "exit" in cmd or "quit" in cmd:
        speak("Goodbye!")
        return True

    # Open websites
    if "open google" in cmd:
        speak("Opening Google...")
        webbrowser.open("https://www.google.com")
        return True
    if "open youtube" in cmd:
        speak("Opening YouTube...")
        webbrowser.open("https://www.youtube.com")
        return True
    if "open github" in cmd:
        speak("Opening GitHub...")
        webbrowser.open("https://github.com")
        return True

    # Open system apps
    if "open calculator" in cmd:
        speak("Opening Calculator...")
        if platform.system() == "Windows":
            subprocess.Popen("calc.exe")
        elif platform.system() == "Linux":
            subprocess.Popen("gnome-calculator")
        return True

    if "open notepad" in cmd:
        speak("Opening Notepad...")
        if platform.system() == "Windows":
            subprocess.Popen("notepad.exe")
        return True

    if "open command prompt" in cmd or "open cmd" in cmd:
        speak("Opening Command Prompt...")
        if platform.system() == "Windows":
            subprocess.Popen("cmd.exe")
        return True

    # Add more apps or websites here as needed

    return False

# ---------------- Main Assistant ---------------- #
def main():
    print("Omega Assistant is ready. Say 'Omega' to activate.")
    while True:
        text = listen(timeout=3, phrase_time=3)
        if not text:
            continue

        print(f"🎤 Heard: {text}")

        # Wake word detection
        if "omega" in text or "mega" in text or "oma" in text:
            speak("Yes, I am listening. What do you want?")
            query = listen(timeout=6, phrase_time=10)
            print(f"🗣️ You said: {query}")

            if not query:
                speak("I did not catch that. Please try again.")
                continue

            # Check system commands first
            if system_command(query):
                continue

            # Otherwise, ask OpenAI for deep response
            start_time = time.time()
            reply = ask_openai(query)
            end_time = time.time()

            print(f"⏱️ Response time: {round(end_time - start_time, 2)} seconds")
            speak(reply)

if __name__ == "__main__":
    main()
