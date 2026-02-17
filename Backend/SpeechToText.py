import time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from dotenv import dotenv_values
import mtranslate as mt


# -------------------- PATH SETUP --------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Data"
FRONTEND_FILES_DIR = BASE_DIR / "Frontend" / "Files"

DATA_DIR.mkdir(exist_ok=True)
FRONTEND_FILES_DIR.mkdir(parents=True, exist_ok=True)

VOICE_HTML_PATH = DATA_DIR / "Voice.html"


# -------------------- ENV --------------------

env_vars = dotenv_values(BASE_DIR / ".env")
InputLanguage = env_vars.get("InputLanguage", "en-US")


# -------------------- HTML TEMPLATE --------------------

HTML_TEMPLATE = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Speech Recognition</title>
</head>
<body>
    <button id="start" onclick="startRecognition()">Start</button>
    <button id="end" onclick="stopRecognition()">Stop</button>
    <p id="output"></p>

    <script>
        const output = document.getElementById('output');
        let recognition;

        function startRecognition() {{
            recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
            recognition.lang = '{InputLanguage}';
            recognition.continuous = true;

            recognition.onresult = function(event) {{
                const transcript = event.results[event.results.length - 1][0].transcript;
                output.textContent += transcript;
            }};

            recognition.start();
        }}

        function stopRecognition() {{
            if (recognition) {{
                recognition.stop();
            }}
        }}
    </script>
</body>
</html>
"""

VOICE_HTML_PATH.write_text(HTML_TEMPLATE, encoding="utf-8")


# -------------------- STATUS HANDLER --------------------

def SetAssistantStatus(status):
    (FRONTEND_FILES_DIR / "Status.data").write_text(status, encoding="utf-8")


# -------------------- QUERY MODIFIER --------------------

def QueryModifier(query):
    query = query.lower().strip()

    if not query:
        return ""

    question_words = [
        "how", "what", "who", "where", "when",
        "why", "which", "whose", "whom", "can you"
    ]

    if any(query.startswith(word) for word in question_words):
        if query[-1] not in ['?', '.', '!']:
            query += "?"
    else:
        if query[-1] not in ['?', '.', '!']:
            query += "."

    return query.capitalize()


# -------------------- TRANSLATOR --------------------

def UniversalTranslator(text):
    return mt.translate(text, "en", "auto")


# -------------------- CHROME DRIVER SETUP --------------------

def create_driver():
    chrome_options = Options()

    chrome_options.add_argument("--use-fake-ui-for-media-stream")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")

    # ⚠️ Do NOT enable headless (mic won't work)
    # chrome_options.add_argument("--headless=new")

    return webdriver.Chrome(options=chrome_options)


# -------------------- SPEECH RECOGNITION --------------------

def SpeechRecognition():
    driver = None

    try:
        driver = create_driver()
        driver.get(VOICE_HTML_PATH.as_uri())

        wait = WebDriverWait(driver, 10)

        # Wait for Start button
        start_button = wait.until(
            EC.presence_of_element_located((By.ID, "start"))
        )

        start_button.click()
        print("Listening...")

        while True:
            try:
                output_element = driver.find_element(By.ID, "output")
                text = output_element.text.strip()

                if text:
                    try:
                        stop_button = driver.find_element(By.ID, "end")
                        stop_button.click()
                    except:
                        pass

                    if "en" in InputLanguage.lower():
                        return QueryModifier(text)
                    else:
                        SetAssistantStatus("Translating...")
                        return QueryModifier(UniversalTranslator(text))

                time.sleep(0.3)

            except Exception:
                time.sleep(0.3)

    except TimeoutException:
        print("[SpeechRecognition Error]: Page elements not loaded.")
        return ""

    except Exception as e:
        print(f"[SpeechRecognition Error]: {e}")
        return ""

    finally:
        if driver:
            driver.quit()


# -------------------- TEST MODE --------------------

if __name__ == "__main__":
    while True:
        result = SpeechRecognition()
        print("You Said:", result)