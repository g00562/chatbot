import asyncio
from random import randint
from pathlib import Path
from PIL import Image
import requests
from dotenv import dotenv_values
import base64
import sys
from time import sleep


# -------------------- PATH SETUP --------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Data"
FRONTEND_FILES_DIR = BASE_DIR / "Frontend" / "Files"

DATA_DIR.mkdir(exist_ok=True)
FRONTEND_FILES_DIR.mkdir(parents=True, exist_ok=True)

IMAGE_TRIGGER_FILE = FRONTEND_FILES_DIR / "ImageGeneration.data"


# -------------------- ENV --------------------

env_vars = dotenv_values(BASE_DIR / ".env")
HuggingFaceAPIKey = env_vars.get("HuggingFaceAPIKey")

if not HuggingFaceAPIKey:
    raise ValueError("HuggingFaceAPIKey not found in .env file")

API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0"
HEADERS = {"Authorization": f"Bearer {HuggingFaceAPIKey}"}


# -------------------- IMAGE DISPLAY --------------------

def open_images(prompt):
    safe_prompt = prompt.replace(" ", "_")

    for i in range(1, 5):
        image_path = DATA_DIR / f"{safe_prompt}{i}.jpg"

        if image_path.exists():
            try:
                img = Image.open(image_path)
                img.show()
                sleep(1)
            except Exception as e:
                print(f"[Image Open Error]: {e}")


# -------------------- API QUERY --------------------

async def query(payload):
    try:
        response = await asyncio.to_thread(
            requests.post,
            API_URL,
            headers=HEADERS,
            json=payload,
            timeout=60
        )
        response.raise_for_status()
        return response.content  # HuggingFace returns raw image bytes
    except Exception as e:
        print(f"[Image API Error]: {e}")
        return None


# -------------------- IMAGE GENERATION --------------------

async def generate_images(prompt: str):
    tasks = []

    for i in range(4):
        seed = randint(0, 1000000)
        payload = {
            "inputs": f"{prompt}, high quality, ultra detailed, 4k, seed={seed}"
        }
        tasks.append(asyncio.create_task(query(payload)))

    responses = await asyncio.gather(*tasks)

    safe_prompt = prompt.replace(" ", "_")

    for i, content in enumerate(responses):
        if content:
            image_path = DATA_DIR / f"{safe_prompt}{i + 1}.jpg"
            try:
                with open(image_path, "wb") as f:
                    f.write(content)
            except Exception as e:
                print(f"[Image Save Error]: {e}")


def GenerateImages(prompt: str):
    try:
        try:
            asyncio.run(generate_images(prompt))
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(generate_images(prompt))
            loop.close()

        open_images(prompt)

    except Exception as e:
        print(f"[GenerateImages Error]: {e}")


# -------------------- MAIN TRIGGER LOOP --------------------

def main_loop():
    while True:
        try:
            if IMAGE_TRIGGER_FILE.exists():
                data = IMAGE_TRIGGER_FILE.read_text().strip()

                if "," in data:
                    prompt, status = data.split(",", 1)
                    status = status.strip().lower()

                    if status == "true":
                        print("Generating Images...")
                        GenerateImages(prompt)

                        IMAGE_TRIGGER_FILE.write_text("False, False")
                        break

            sleep(1)

        except Exception:
            sleep(1)


# -------------------- ENTRY --------------------

if __name__ == "__main__":
    main_loop()