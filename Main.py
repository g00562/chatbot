from Frontend.GUI import (
    GraphicalUserInterface,
    SetAssistantStatus,
    ShowTextToScreen,
    TempDirectoryPath,
    SetMicrophoneStatus,
    AnswerModifier,
    QueryModifier,
    GetMicrophoneStatus,
    GetAssistantStatus,
)

from Backend.Model import FirstLayerDMM
from Backend.RealtimeSearchEngine import RealtimeSearchEngine
from Backend.Automation import Automation
from Backend.SpeechToText import SpeechRecognition
from Backend.Chatbot import ChatBot
from Backend.TextToSpeech import TextToSpeech

from dotenv import dotenv_values
from asyncio import run
from time import sleep
from pathlib import Path
import subprocess
import threading
import json
import sys
import os


# -------------------- PATH SETUP (CROSS PLATFORM) --------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "Data"
FRONTEND_DIR = BASE_DIR / "Frontend"
BACKEND_DIR = BASE_DIR / "Backend"


# -------------------- ENV VARIABLES --------------------

env_vars = dotenv_values(BASE_DIR / ".env")
Username = env_vars.get("Username", "User")
Assistantname = env_vars.get("Assistantname", "Assistant")

DefaultMessage = f"""{Username}: Hello {Assistantname}, How are you?
{Assistantname}: Welcome {Username}. I am doing well. How may I help you?"""


functions = ["open", "close", "play", "system", "content", "google search", "youtube search"]
subprocess_list = []


# -------------------- CHAT LOG HANDLING --------------------

def ShowDefaultChatIfNoChats():
    chatlog_path = DATA_DIR / "ChatLog.json"

    DATA_DIR.mkdir(exist_ok=True)

    if not chatlog_path.exists():
        chatlog_path.write_text("[]", encoding="utf-8")

    if len(chatlog_path.read_text(encoding="utf-8")) < 5:
        Path(TempDirectoryPath("Database.data")).write_text("", encoding="utf-8")
        Path(TempDirectoryPath("Responses.data")).write_text(DefaultMessage, encoding="utf-8")


def ReadChatLogJson():
    try:
        with open(DATA_DIR / "ChatLog.json", "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception:
        return []


def ChatLogIntegration():
    json_data = ReadChatLogJson()
    formatted_chatlog = ""

    for entry in json_data:
        if entry["role"] == "user":
            formatted_chatlog += f"{Username}: {entry['content']}\n"
        elif entry["role"] == "assistant":
            formatted_chatlog += f"{Assistantname}: {entry['content']}\n"

    Path(TempDirectoryPath("Database.data")).write_text(
        AnswerModifier(formatted_chatlog),
        encoding="utf-8"
    )


def ShowChatOnGUI():
    db_path = Path(TempDirectoryPath("Database.data"))
    if db_path.exists():
        data = db_path.read_text(encoding="utf-8")
        if data.strip():
            Path(TempDirectoryPath("Responses.data")).write_text(
                data,
                encoding="utf-8"
            )


# -------------------- INITIAL SETUP --------------------

def InitialExecution():
    SetMicrophoneStatus("False")
    ShowTextToScreen("")
    ShowDefaultChatIfNoChats()
    ChatLogIntegration()
    ShowChatOnGUI()


# -------------------- MAIN EXECUTION --------------------

def MainExecution():
    try:
        TaskExecution = False
        ImageExecution = False
        ImageGenerationQuery = ""

        SetAssistantStatus("Listening...")
        Query = SpeechRecognition()

        if not Query:
            return

        ShowTextToScreen(f"{Username}: {Query}")
        SetAssistantStatus("Thinking...")

        Decision = FirstLayerDMM(Query)

        G = any(i.startswith("general") for i in Decision)
        R = any(i.startswith("realtime") for i in Decision)

        Merged_query = " and ".join(
            " ".join(i.split()[1:])
            for i in Decision
            if i.startswith(("general", "realtime"))
        )

        # ---------- Image Generation ----------
        for queries in Decision:
            if "generate" in queries:
                ImageGenerationQuery = str(queries)
                ImageExecution = True

        if ImageExecution:
            image_data_path = FRONTEND_DIR / "Files" / "ImageGeneration.data"
            image_data_path.write_text(f"{ImageGenerationQuery},True")

            subprocess.Popen(
                [sys.executable, str(BACKEND_DIR / "ImageGeneration.py")],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

        # ---------- Automation ----------
        for queries in Decision:
            if not TaskExecution and any(queries.startswith(func) for func in functions):
                run(Automation(list(Decision)))
                TaskExecution = True

        # ---------- Realtime ----------
        if R:
            SetAssistantStatus("Searching...")
            Answer = RealtimeSearchEngine(QueryModifier(Merged_query))

        # ---------- General ----------
        elif G:
            QueryFinal = Merged_query
            Answer = ChatBot(QueryModifier(QueryFinal))

        # ---------- Exit ----------
        elif any("exit" in q for q in Decision):
            Answer = "Okay, Bye!"
            ShowTextToScreen(f"{Assistantname}: {Answer}")
            TextToSpeech(Answer)
            os._exit(0)

        else:
            return

        ShowTextToScreen(f"{Assistantname}: {Answer}")
        SetAssistantStatus("Answering...")
        TextToSpeech(Answer)

    except Exception as e:
        print(f"[MainExecution Error]: {e}")


# -------------------- THREADS --------------------

def FirstThread():
    while True:
        try:
            CurrentStatus = GetMicrophoneStatus().lower()

            if CurrentStatus == "true":
                MainExecution()

            elif CurrentStatus == "false":
                if "Available..." not in GetAssistantStatus():
                    SetAssistantStatus("Available...")
                sleep(0.1)

        except Exception:
            sleep(1)


def SecondThread():
    GraphicalUserInterface()


# -------------------- ENTRY POINT --------------------

if __name__ == "__main__":
    InitialExecution()

    thread1 = threading.Thread(target=FirstThread, daemon=True)
    thread1.start()

    SecondThread()