import asyncio
import webbrowser
import os
import platform
import subprocess


# -------------------- AUTOMATION FUNCTION --------------------

async def Automation(commands: list):

    system_name = platform.system()

    for command in commands:

        # ---------------- OPEN ----------------
        if command.startswith("open"):
            app = command.replace("open", "").strip()

            if app.startswith("http"):
                webbrowser.open(app)
            else:
                try:
                    if system_name == "Windows":
                        os.startfile(app)
                    elif system_name == "Darwin":  # macOS
                        subprocess.Popen(["open", app])
                    else:
                        subprocess.Popen([app])
                except Exception as e:
                    print(f"[Open Error]: {e}")

        # ---------------- CLOSE ----------------
        elif command.startswith("close"):
            app = command.replace("close", "").strip()

            try:
                if system_name == "Windows":
                    subprocess.call(["taskkill", "/IM", f"{app}.exe", "/F"])
                elif system_name == "Darwin":
                    subprocess.call(["pkill", app])
            except Exception as e:
                print(f"[Close Error]: {e}")

        # ---------------- GOOGLE SEARCH ----------------
        elif command.startswith("google search"):
            query = command.replace("google search", "").strip()
            webbrowser.open(f"https://www.google.com/search?q={query}")

        # ---------------- YOUTUBE SEARCH ----------------
        elif command.startswith("youtube search"):
            query = command.replace("youtube search", "").strip()
            webbrowser.open(f"https://www.youtube.com/results?search_query={query}")

        # ---------------- PLAY ----------------
        elif command.startswith("play"):
            song = command.replace("play", "").strip()
            webbrowser.open(f"https://www.youtube.com/results?search_query={song}")

        # ---------------- SYSTEM CONTROLS ----------------
        elif command.startswith("system"):
            task = command.replace("system", "").strip().lower()

            try:
                if "volume up" in task:
                    print("Volume up not implemented cross-platform.")
                elif "volume down" in task:
                    print("Volume down not implemented cross-platform.")
                elif "mute" in task:
                    print("Mute not implemented cross-platform.")
            except Exception as e:
                print(f"[System Error]: {e}")

        # ---------------- EXIT ----------------
        elif command.startswith("exit"):
            os._exit(0)

    return True