# ==========================
# Jarvis File Open Tool (Fully Fixed)
# ==========================

import os
import subprocess
import sys
import logging
from fuzzywuzzy import process
from livekit.agents import function_tool
import asyncio

# Optional window focus
try:
    import pygetwindow as gw
except ImportError:
    gw = None

# Safe stdout UTF-8 setup
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Jarvis_FileOpen")


# --------------------------
# Focus window function (optional)
# --------------------------
async def focus_window(title_keyword: str) -> bool:
    if not gw:
        return False
    await asyncio.sleep(1.0)  # wait for window to open
    title_keyword = title_keyword.lower().strip()
    for window in gw.getAllWindows():
        if title_keyword in window.title.lower():
            if window.isMinimized:
                window.restore()
            window.activate()
            return True
    return False


# --------------------------
# Index files from folders
# --------------------------
async def index_files(base_dirs):
    file_index = []
    for base_dir in base_dirs:
        for root, _, files in os.walk(base_dir):
            for f in files:
                file_index.append({
                    "name": f,
                    "path": os.path.join(root, f),
                    "type": "file"
                })
    return file_index


# --------------------------
# Search file with fuzzy match
# --------------------------
async def search_file(query, index):
    choices = [item["name"] for item in index]
    if not choices:
        return None
    best_match, score = process.extractOne(query, choices)
    if score < 50:
        return None
    for item in index:
        if item["name"] == best_match:
            return item
    return None


# --------------------------
# Open file or folder
# --------------------------
async def open_file(item):
    try:
        if os.name == 'nt':
            os.startfile(item["path"])
        else:
            subprocess.call(['open' if sys.platform == 'darwin' else 'xdg-open', item["path"]])
        await focus_window(item["name"])
        return f"✅ File open হয়েছে: {item['name']}"
    except Exception as e:
        return f"❌ File open করতে ব্যর্থ: {e}"


# --------------------------
# Handle user command
# --------------------------
async def handle_command(command, index):
    item = await search_file(command, index)
    if item:
        return await open_file(item)
    else:
        return "❌ কোন file match হয়নি।"


# --------------------------
# Main function for Jarvis
# --------------------------
# ==========================
# Main function for Jarvis (with Windows apps support)
# ==========================
@function_tool
async def Play_file(name: str) -> str:
    """
    Jarvis function: ফাইল, folder, বা Windows apps open করবে।
    - name: ফাইল/ফোল্ডারের নাম বা app
    """
    windows_apps = {
        "start menu": 'start menu:',
        "control panel": 'control',
        "settings": 'start ms-settings:',
        "calculator": 'calc',
        "notepad": 'notepad',
        "paint": 'mspaint',
        "command prompt": 'cmd'
    }

    name_lower = name.lower().strip()
    if name_lower in windows_apps:
        cmd = windows_apps[name_lower]
        try:
            subprocess.run(cmd, shell=True)
            return f"🚀 {name} খুলে দেওয়া হয়েছে।"
        except Exception as e:
            return f"❌ {name} open করতে ব্যর্থ: {e}"

    # ফাইল/folder search & open
    folders_to_index = [
        "C:/Users",
        "D:/",
        "C:/Downloads",
        "C:/Documents",
        "C:/Desktop"
    ]
    index = await index_files(folders_to_index)
    return await handle_command(name.strip(), index)
