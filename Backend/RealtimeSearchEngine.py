from pathlib import Path
from dotenv import dotenv_values
from groq import Groq
from googlesearch import search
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

BASE_SYSTEM_PROMPT = f"""
Hello, I am {Username}.
You are a very accurate and advanced AI chatbot named {Assistantname}.
Provide answers professionally with proper grammar and punctuation.
Answer only using the provided data when possible.
"""


# -------------------- CHAT LOG HANDLER --------------------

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


# -------------------- GOOGLE SEARCH --------------------

def GoogleSearch(query):
    try:
        results = list(search(query, advanced=True, num_results=5))

        answer = f"Search results for '{query}':\n[start]\n"

        for result in results:
            answer += f"Title: {result.title}\n"
            answer += f"Description: {result.description}\n\n"

        answer += "[end]"
        return answer

    except Exception:
        return f"No search results found for '{query}'.\n[start]\n[end]"


# -------------------- REALTIME INFO --------------------

def Information():
    now = datetime.datetime.now()

    return f"""
Use this real-time information if needed:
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


# -------------------- REALTIME SEARCH ENGINE --------------------

def RealtimeSearchEngine(prompt):
    try:
        messages = load_chatlog()
        messages.append({"role": "user", "content": prompt})

        search_data = GoogleSearch(prompt)

        system_messages = [
            {"role": "system", "content": BASE_SYSTEM_PROMPT},
            {"role": "system", "content": search_data},
            {"role": "system", "content": Information()},
        ]

        completion = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=system_messages + messages,
            max_tokens=2048,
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

    except Exception as e:
        print(f"[RealtimeSearchEngine Error]: {e}")
        return "An error occurred while retrieving real-time information."


# -------------------- TEST MODE --------------------

if __name__ == "__main__":
    while True:
        prompt = input("Enter Your Query: ")
        print(RealtimeSearchEngine(prompt))