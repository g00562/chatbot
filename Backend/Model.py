from dotenv import dotenv_values
import cohere


# -------------------- ENV --------------------

env_vars = dotenv_values(".env")
CohereAPIKey = env_vars.get("CohereAPIKey")

if not CohereAPIKey:
    raise ValueError("CohereAPIKey not found in .env file")

co = cohere.Client(api_key=CohereAPIKey)


# -------------------- VALID FUNCTIONS --------------------

funcs = [
    "exit",
    "general",
    "realtime",
    "open",
    "close",
    "play",
    "generate image",
    "system",
    "content",
    "google search",
    "youtube search",
    "reminder",
]


# -------------------- PREAMBLE --------------------

preamble = """
You are a Decision-Making Model.
Do NOT answer queries.
Classify them strictly into predefined formats.

Respond ONLY with:
- general (query)
- realtime (query)
- open (app)
- close (app)
- play (song)
- generate image (prompt)
- reminder (datetime message)
- system (task)
- content (topic)
- google search (topic)
- youtube search (topic)
- exit

If multiple tasks are present, separate with commas.
If unsure, respond with 'general (query)'.
"""


# -------------------- CHAT HISTORY EXAMPLES --------------------

ChatHistory = [
    {"role": "User", "message": "how are you ?"},
    {"role": "Chatbot", "message": "general how are you ?"},
    {"role": "User", "message": "open chrome and firefox"},
    {"role": "Chatbot", "message": "open chrome, open firefox"},
    {"role": "User", "message": "bye"},
    {"role": "Chatbot", "message": "exit"},
]


# -------------------- DECISION MODEL --------------------

def FirstLayerDMM(prompt: str):
    try:
        response = co.chat(
            model="command-r-plus",
            message=prompt,
            temperature=0.3,
            chat_history=ChatHistory,
            preamble=preamble,
        )

        raw_text = response.text.strip()

        # Clean output
        raw_text = raw_text.replace("\n", "")
        parts = [part.strip() for part in raw_text.split(",")]

        # Filter only valid function outputs
        filtered = []
        for part in parts:
            for func in funcs:
                if part.startswith(func):
                    filtered.append(part)

        if not filtered:
            return [f"general {prompt}"]

        return filtered

    except Exception as e:
        print(f"[FirstLayerDMM Error]: {e}")
        return [f"general {prompt}"]


# -------------------- TEST MODE --------------------

if __name__ == "__main__":
    while True:
        user_input = input(">>> ")
        print(FirstLayerDMM(user_input))