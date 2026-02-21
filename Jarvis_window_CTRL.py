# ==========================================
# Jarvis Window / System Control (Fixed)
# ==========================================

import os
import subprocess
import asyncio
import logging

# Optional fuzzy search
try:
    from fuzzywuzzy import process
except:
    process = None

# Optional LiveKit decorator
try:
    from livekit.agents import function_tool
except ImportError:
    def function_tool(func):
        return func

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Jarvis_PC_CTRL")

# ==========================================
# WINDOWS COMMON APP PATHS
# ==========================================
WINDOWS_APP_PATHS = {
    "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "notepad": r"C:\Windows\system32\notepad.exe",
    "word": r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
    "excel": r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE",
    "powershell": r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
}

# ==========================================
# APP OPEN / CLOSE
# ==========================================

@function_tool
async def open_app(app_name: str) -> str:
    try:
        app_name_lower = app_name.lower()
        exe_path = WINDOWS_APP_PATHS.get(app_name_lower, app_name)

        if not os.path.exists(exe_path):
            return f"❌ Cannot find {app_name}. Provide full path or add to WINDOWS_APP_PATHS."

        subprocess.Popen(exe_path, shell=True)
        return f"✅ Opened {app_name}"
    except Exception as e:
        return f"❌ Error opening app: {e}"


@function_tool
async def close_app(app_name: str) -> str:
    try:
        subprocess.run(
            ["taskkill", "/im", f"{app_name}.exe", "/f"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        return f"✅ Closed {app_name}"
    except Exception as e:
        return f"❌ Error closing app: {e}"


# ==========================================
# FOLDER / FILE
# ==========================================

@function_tool
async def folder_file(command: str) -> str:
    try:
        command = command.lower()

        if "open folder" in command:
            folder_name = command.replace("open folder", "").strip()
            path = os.path.join("D:/", folder_name)

            if os.path.exists(path):
                os.startfile(path)
                return f"✅ Opened folder {folder_name}"
            else:
                return "❌ Folder not found"

        if os.path.exists(command):
            os.startfile(command)
            return f"✅ Opened {command}"

        return "❌ File/Folder not found"

    except Exception as e:
        return f"❌ Folder/File error: {e}"


# ==========================================
# WIFI CONTROL
# ==========================================

@function_tool
async def wifi_toggle(state: str) -> str:
    try:
        state = state.lower()

        if state == "off":
            subprocess.run(
                ["netsh", "interface", "set", "interface", "Wi-Fi", "disable"]
            )
            return "✅ WiFi turned OFF"

        elif state == "on":
            subprocess.run(
                ["netsh", "interface", "set", "interface", "Wi-Fi", "enable"]
            )
            return "✅ WiFi turned ON"

        return "❌ Invalid WiFi command"

    except Exception as e:
        return f"❌ WiFi error: {e}"


# ==========================================
# BLUETOOTH CONTROL
# ==========================================

@function_tool
async def bluetooth_toggle(state: str) -> str:
    try:
        state = state.lower()

        ps_cmd = f"""
        Get-PnpDevice -Class Bluetooth |
        Where-Object {{$_.Status -eq 'OK'}} |
        ForEach-Object {{

            {'Disable-PnpDevice -InstanceId $_.InstanceId -Confirm:$false' if state=='off'
            else 'Enable-PnpDevice -InstanceId $_.InstanceId -Confirm:$false'}
        }}
        """

        subprocess.run(["powershell", "-Command", ps_cmd])
        return f"✅ Bluetooth turned {state}"

    except Exception as e:
        return f"❌ Bluetooth error: {e}"


# ==========================================
# AIRPLANE MODE (Simulation)
# ==========================================

@function_tool
async def airplane_mode_toggle(state: str) -> str:
    state = state.lower()
    if state not in ["on", "off"]:
        return "❌ Invalid Airplane command"

    return f"✈ Airplane mode set to {state} (simulation)"


# ==========================================
# SHUTDOWN / RESTART
# ==========================================

@function_tool
async def shutdown_pc(mode: str = "shutdown") -> str:
    try:
        if mode == "restart":
            subprocess.run("shutdown /r /t 0", shell=True)
            return "♻ Restarting PC..."

        elif mode == "shutdown":
            subprocess.run("shutdown /s /t 0", shell=True)
            return "🛑 Shutting down PC..."

        return "❌ Invalid shutdown mode"

    except Exception as e:
        return f"❌ Shutdown error: {e}"
