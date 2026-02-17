from pathlib import Path
from dotenv import dotenv_values
from groq import Groq
import requests
import datetime
import json


# -------------------- PATH SETUP --------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Data"
CHATLOG_PATH = DATA_DIR / "ChatLog.json"

DATA_DIR.mkdir(exist_ok=True)


# -------------------- ENV --------------------

env_vars = dotenv_values(BASE_DIR / ".env")

Username = env_vars.get("Username", "User")
Assistantname = env_vars.get("Assistantname", "Assistant")
GroqAPIKey = env_vars.get("GroqAPIKey")

if not GroqAPIKey:
    raise ValueError("GroqAPIKey not found in .env file")

client = Groq(api_key=GroqAPIKey)


# -------------------- SYSTEM PROMPT --------------------

SYSTEM_PROMPT = f"""
Hello, I am {Username}.
You are a very accurate and advanced AI chatbot named {Assistantname}.
Do not tell time unless asked.
Reply only in English.
Do not provide extra notes.
Do not mention training data.
Keep answers clear and concise.
"""


# -------------------- CHAT LOG HANDLING --------------------

def load_chatlog():
    if not CHATLOG_PATH.exists():
        CHATLOG_PATH.write_text("[]", encoding="utf-8")
        return []

    try:
        return json.loads(CHATLOG_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        CHATLOG_PATH.write_text("[]", encoding="utf-8")
        return []


def save_chatlog(messages):
    CHATLOG_PATH.write_text(
        json.dumps(messages, indent=4),
        encoding="utf-8"
    )


# -------------------- REALTIME INFO --------------------

def RealtimeInformation():
    now = datetime.datetime.now()

    return f"""
Use this real-time information if required:
Day: {now.strftime('%A')}
Date: {now.strftime('%d')}
Month: {now.strftime('%B')}
Year: {now.strftime('%Y')}
Time: {now.strftime('%H')}:{now.strftime('%M')}:{now.strftime('%S')}
"""


# -------------------- ANSWER CLEANER --------------------

def AnswerModifier(answer):
    lines = answer.split("\n")
    non_empty = [line.strip() for line in lines if line.strip()]
    return "\n".join(non_empty)


# -------------------- CHATBOT FUNCTION --------------------

def ChatBot(query):
    try:
        messages = load_chatlog()
        messages.append({"role": "user", "content": query})

        completion = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "system", "content": RealtimeInformation()},
            ] + messages,
            max_tokens=1024,
            temperature=0.7,
            top_p=1,
            stream=True,
        )

        answer = ""

        for chunk in completion:
            if chunk.choices[0].delta.content:
                answer += chunk.choices[0].delta.content

        answer = answer.replace("</s>", "").strip()
        answer = AnswerModifier(answer)

        messages.append({"role": "assistant", "content": answer})
        save_chatlog(messages)

        return answer

    except requests.exceptions.RequestException:
        save_chatlog([])
        return "Connection error. Please check your internet connection."

    except Exception as e:
        print(f"[ChatBot Error]: {e}")
        save_chatlog([])
        return "An unexpected error occurred. Please try again."


# -------------------- TEST MODE --------------------

if __name__ == "__main__":
    while True:
        user_input = input("Enter Your Question: ")
        response = ChatBot(user_input)
        print(response)