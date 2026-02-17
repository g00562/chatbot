import asyncio
import random
import os
import sys
from pathlib import Path

import pygame
import edge_tts
from dotenv import dotenv_values


# -------------------- PATH SETUP --------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Data"
DATA_DIR.mkdir(exist_ok=True)

AUDIO_FILE = DATA_DIR / "speech.mp3"


# -------------------- ENV --------------------

env_vars = dotenv_values(BASE_DIR / ".env")
AssistantVoice = env_vars.get("AssistantVoice", "en-US-AriaNeural")


# -------------------- ASYNC AUDIO GENERATION --------------------

async def TextToAudioFile(text: str) -> None:
    if AUDIO_FILE.exists():
        AUDIO_FILE.unlink()

    communicate = edge_tts.Communicate(
        text,
        AssistantVoice,
        pitch="+5Hz",
        rate="+13%",
    )

    await communicate.save(str(AUDIO_FILE))


# -------------------- TTS CORE --------------------

def TTS(text, func=lambda r=None: True):
    try:
        # Generate audio file safely
        try:
            asyncio.run(TextToAudioFile(text))
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(TextToAudioFile(text))
            loop.close()

        # Initialize mixer safely
        pygame.mixer.init()
        pygame.mixer.music.load(str(AUDIO_FILE))
        pygame.mixer.music.play()

        clock = pygame.time.Clock()

        while pygame.mixer.music.get_busy():
            if not func():
                break
            clock.tick(10)

        return True

    except Exception as e:
        print(f"[TTS Error]: {e}")
        return False

    finally:
        try:
            pygame.mixer.music.stop()
            pygame.mixer.quit()
        except Exception:
            pass


# -------------------- SMART SPEECH CONTROL --------------------

def TextToSpeech(text, func=lambda r=None: True):
    text = str(text).strip()
    sentences = text.split(".")

    short_responses = [
        "The rest of the result has been printed to the chat screen. Please check it.",
        "You can see the rest of the text on the chat screen.",
        "The remaining part of the text is now on the chat screen.",
        "Please check the chat screen for more information.",
        "The complete answer is available on the chat screen.",
    ]

    # If text is very long, speak summary only
    if len(sentences) > 4 and len(text) >= 250:
        summary = ".".join(sentences[:2]).strip() + ". "
        summary += random.choice(short_responses)
        TTS(summary, func)
    else:
        TTS(text, func)


# -------------------- TEST MODE --------------------

if __name__ == "__main__":
    while True:
        user_input = input("Enter text: ")
        if user_input.lower() == "exit":
            sys.exit()
        TextToSpeech(user_input)