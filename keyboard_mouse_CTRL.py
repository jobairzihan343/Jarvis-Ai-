import pyautogui
import asyncio
import time
import sys
from datetime import datetime
from pynput.keyboard import Key, Controller as KeyboardController
from pynput.mouse import Button, Controller as MouseController
from typing import List
from livekit.agents import function_tool
import pyperclip  # For Unicode-safe typing

# Fix Windows Unicode console issue
try:
    sys.stdout.reconfigure(encoding="utf-8")
except AttributeError:
    pass

# ---------------------
# SafeController Class
# ---------------------
class SafeController:
    def __init__(self):
        self.active = False
        self.activation_time = None
        self.keyboard = KeyboardController()
        self.mouse = MouseController()
        self.valid_keys = set("abcdefghijklmnopqrstuvwxyz1234567890")

        self.special_keys = {
            "enter": Key.enter,
            "space": Key.space,
            "tab": Key.tab,
            "shift": Key.shift,
            "ctrl": Key.ctrl,
            "alt": Key.alt,
            "esc": Key.esc,
            "backspace": Key.backspace,
            "delete": Key.delete,
            "up": Key.up,
            "down": Key.down,
            "left": Key.left,
            "right": Key.right,
            "caps_lock": Key.caps_lock,
            "cmd": Key.cmd,
            "win": Key.cmd,
            "home": Key.home,
            "end": Key.end,
            "page_up": Key.page_up,
            "page_down": Key.page_down
        }

    # ------------------ Utility ------------------
    def resolve_key(self, key):
        return self.special_keys.get(key.lower(), key)

    def log(self, action: str):
        # UTF-8 SAFE LOGGING
        with open("control_log.txt", "a", encoding="utf-8") as f:
            f.write(f"{datetime.now()}: {action}\n")

    def activate(self, token=None):
        if token != "my_secret_token":
            self.log("Activation failed.")
            return
        self.active = True
        self.activation_time = time.time()
        self.log("Controller activated.")

    def deactivate(self):
        self.active = False
        self.log("Controller deactivated.")

    def is_active(self):
        return self.active

    # ------------------ Mouse ------------------
    async def move_cursor(self, direction: str, distance: int = 100):
        if not self.is_active():
            return "Controller inactive"

        x, y = self.mouse.position
        if direction == "left":
            self.mouse.position = (x - distance, y)
        elif direction == "right":
            self.mouse.position = (x + distance, y)
        elif direction == "up":
            self.mouse.position = (x, y - distance)
        elif direction == "down":
            self.mouse.position = (x, y + distance)

        await asyncio.sleep(0.2)
        self.log(f"Mouse moved {direction}")
        return f"Moved mouse {direction}"

    async def mouse_click(self, button: str = "left"):
        if not self.is_active():
            return "Controller inactive"

        if button == "left":
            self.mouse.click(Button.left, 1)
        elif button == "right":
            self.mouse.click(Button.right, 1)
        elif button == "double":
            self.mouse.click(Button.left, 2)

        await asyncio.sleep(0.2)
        self.log(f"Mouse click {button}")
        return f"{button} click"

    async def scroll_cursor(self, direction: str, amount: int = 10):
        if not self.is_active():
            return "Controller inactive"

        if direction == "up":
            pyautogui.scroll(amount)
        elif direction == "down":
            pyautogui.scroll(-amount)

        await asyncio.sleep(0.2)
        self.log(f"Scrolled {direction}")
        return f"Scrolled {direction}"

    # ------------------ Unicode Safe Typing ------------------
    async def type_text(self, text: str):
        if not self.is_active():
            return "Controller inactive"
        try:
            import pyperclip
            import pyautogui

            # Copy text to clipboard
            pyperclip.copy(text)

            # Use pyautogui to paste (more reliable than pynput for Unicode)
            pyautogui.hotkey('ctrl', 'v')
            await asyncio.sleep(0.2)

            self.log(f"Typed text: {text}")
            return f"Typed: {text}"
        except Exception as e:
            return f"Typing error: {e}"

    # ------------------ Keyboard ------------------
    async def press_key(self, key: str):
        if not self.is_active():
            return "Controller inactive"
        if key.lower() not in self.special_keys and key.lower() not in self.valid_keys:
            return f"Invalid key: {key}"
        k = self.resolve_key(key)
        try:
            self.keyboard.press(k)
            self.keyboard.release(k)
        except Exception as e:
            return f"Key error: {e}"
        await asyncio.sleep(0.2)
        self.log(f"Pressed key {key}")
        return f"Key {key} pressed"

    async def press_hotkey(self, keys: List[str]):
        if not self.is_active():
            return "Controller inactive"
        resolved = []
        for k in keys:
            if k.lower() not in self.special_keys and k.lower() not in self.valid_keys:
                return f"Invalid key in hotkey: {k}"
            resolved.append(self.resolve_key(k))
        for k in resolved:
            self.keyboard.press(k)
        for k in reversed(resolved):
            self.keyboard.release(k)
        await asyncio.sleep(0.3)
        self.log(f"Hotkey {' + '.join(keys)}")
        return f"Hotkey {' + '.join(keys)} pressed"

    # ------------------ Volume ------------------
    async def control_volume(self, action: str):
        if not self.is_active():
            return "Controller inactive"
        if action == "up":
            pyautogui.press("volumeup")
        elif action == "down":
            pyautogui.press("volumedown")
        elif action == "mute":
            pyautogui.press("volumemute")
        await asyncio.sleep(0.2)
        self.log(f"Volume {action}")
        return f"Volume {action}"

    # ------------------ Swipe Gesture ------------------
    async def swipe_gesture(self, direction: str):
        if not self.is_active():
            return "Controller inactive"
        screen_width, screen_height = pyautogui.size()
        x, y = screen_width // 2, screen_height // 2
        try:
            if direction == "up":
                pyautogui.moveTo(x, y + 200)
                pyautogui.dragTo(x, y - 200, duration=0.4)
            elif direction == "down":
                pyautogui.moveTo(x, y - 200)
                pyautogui.dragTo(x, y + 200, duration=0.4)
            elif direction == "left":
                pyautogui.moveTo(x + 200, y)
                pyautogui.dragTo(x - 200, y, duration=0.4)
            elif direction == "right":
                pyautogui.moveTo(x - 200, y)
                pyautogui.dragTo(x + 200, y, duration=0.4)
        except Exception:
            pass
        await asyncio.sleep(0.3)
        self.log(f"Swipe {direction}")
        return f"Swipe {direction}"

    # ------------------ Start Menu ------------------
    async def open_start_menu(self):
        if not self.is_active():
            return "Controller inactive"
        try:
            self.keyboard.press(Key.cmd)
            self.keyboard.release(Key.cmd)
            await asyncio.sleep(0.2)
            self.log("Opened Start Menu")
            return "✅ Start Menu opened"
        except Exception as e:
            return f"❌ Failed to open Start Menu: {e}"

# ------------------------------
# LiveKit Tool Wrappers
# ------------------------------

controller = SafeController()

async def with_temporary_activation(fn, *args, **kwargs):
    controller.activate("my_secret_token")
    result = await fn(*args, **kwargs)
    await asyncio.sleep(1)
    controller.deactivate()
    return result

@function_tool
async def move_cursor_tool(direction: str, distance: int = 100):
    return await with_temporary_activation(controller.move_cursor, direction, distance)

@function_tool
async def mouse_click_tool(button: str = "left"):
    return await with_temporary_activation(controller.mouse_click, button)

@function_tool
async def scroll_cursor_tool(direction: str, amount: int = 10):
    return await with_temporary_activation(controller.scroll_cursor, direction, amount)

@function_tool
async def type_text_tool(text: str):
    return await with_temporary_activation(controller.type_text, text)

@function_tool
async def press_key_tool(key: str):
    return await with_temporary_activation(controller.press_key, key)

@function_tool
async def press_hotkey_tool(keys: List[str]):
    return await with_temporary_activation(controller.press_hotkey, keys)

@function_tool
async def control_volume_tool(action: str):
    return await with_temporary_activation(controller.control_volume, action)

@function_tool
async def swipe_gesture_tool(direction: str):
    return await with_temporary_activation(controller.swipe_gesture, direction)

@function_tool
async def open_start_menu_tool():
    return await with_temporary_activation(controller.open_start_menu)
