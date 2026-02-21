# ==============================
# Jarvis AI Agent - সম্পূর্ণ বাংলায় সংস্করণ
# ==============================

from dotenv import load_dotenv
from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions, function_tool
from livekit.plugins import (
    google,
    noise_cancellation,
)

import os
from threading import Thread
import yt_dlp

# pyperclip error handling
try:
    import pyperclip
    CLIPBOARD_AVAILABLE = True
except ImportError:
    CLIPBOARD_AVAILABLE = False

from Jarvis_prompts import behavior_prompts, Reply_prompts
from Jarvis_google_search import google_search, get_current_datetime
from jarvis_get_whether import get_weather
from Jarvis_window_CTRL import (
    open_app,
    close_app,
    folder_file,
    wifi_toggle,
    bluetooth_toggle,
    airplane_mode_toggle,
    shutdown_pc
)
from Jarvis_file_opner import Play_file
from keyboard_mouse_CTRL import (
    move_cursor_tool,
    mouse_click_tool,
    scroll_cursor_tool,
    type_text_tool,
    press_key_tool,
    swipe_gesture_tool,
    press_hotkey_tool,
    control_volume_tool,
    open_start_menu_tool
)

load_dotenv()


# ==============================
# 🎥 Universal Video Download Tool with Progress & Safe Clipboard
# ==============================
@function_tool
async def download_video() -> str:
    """
    Clipboard থেকে video link নেবে এবং
    yt-dlp ব্যবহার করে download করবে
    C:/Users/stum1322900/Downloads/jervis_dawnlode
    """
    # Clipboard থেকে link
    if CLIPBOARD_AVAILABLE:
        try:
            video_link = pyperclip.paste().strip()
        except Exception:
            return "❌ Clipboard access error! আগে link copy করুন।"
    else:
        return "❌ pyperclip module নেই। Clipboard ব্যবহার করা সম্ভব নয়।"

    if not video_link.startswith("http"):
        return "❌ Clipboard এ valid video link পাওয়া যায়নি। আগে link copy করুন।"

    # Safe download folder
    download_path = os.path.normpath(r"C:\Users\stum1322900\Downloads\jervis_dawnlode")
    if not os.path.exists(download_path):
        os.makedirs(download_path)

    # Progress hook
    def progress_hook(d):
        if d['status'] == 'downloading':
            percent = d.get('_percent_str', '0.0%')
            print(f"⏳ Downloading: {percent.strip()}")
        elif d['status'] == 'finished':
            print(f"✅ Download Complete: {d['filename']}")

    # Filename safe for Windows
    ydl_opts = {
        'outtmpl': os.path.join(download_path, '%(title).200s.%(ext)s'),
        'progress_hooks': [progress_hook],
        'restrictfilenames': True,  # Remove invalid chars
    }

    def run_download():
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([video_link])
        except Exception as e:
            print(f"❌ Download failed: {str(e)}")

    Thread(target=run_download, daemon=True).start()

    return f"✅ Download শুরু হয়েছে। File যাবে: {download_path}. Progress console-এ দেখাবে।"


# ==============================
# Agent ক্লাস
# ==============================
class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=behavior_prompts,
            tools=[
                google_search,
                get_current_datetime,
                get_weather,
                open_app,
                close_app,
                folder_file,
                Play_file,
                wifi_toggle,
                bluetooth_toggle,
                airplane_mode_toggle,
                shutdown_pc,
                move_cursor_tool,
                mouse_click_tool,
                scroll_cursor_tool,
                type_text_tool,
                press_key_tool,
                press_hotkey_tool,
                control_volume_tool,
                swipe_gesture_tool,
                open_start_menu_tool,
                download_video   # ✅ Universal Downloader
            ]
        )


# ==============================
# Agent এন্ট্রি পয়েন্ট
# ==============================
async def entrypoint(ctx: agents.JobContext):
    session = AgentSession(
        llm=google.beta.realtime.RealtimeModel()
    )

    await session.start(
        room=ctx.room,
        agent=Assistant(),
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(),
            video_enabled=True
        ),
    )

    await ctx.connect()

    await session.generate_reply(
        instructions=Reply_prompts
    )


# ==============================
# প্রোগ্রাম রান
# ==============================
if __name__ == "__main__":
    agents.cli.run_app(
        agents.WorkerOptions(entrypoint_fnc=entrypoint)
    )