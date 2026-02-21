# ============================
# Full Jarvis AI (Bangla Version)
# ============================

import os
import sys
import asyncio
import subprocess
import logging
import webbrowser
from threading import Timer
from datetime import datetime
from dotenv import load_dotenv
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
import uvicorn

# ----------------------------
# Load environment
# ----------------------------
load_dotenv()

# ----------------------------
# Logging
# ----------------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("JarvisFull")

# ----------------------------
# AI Prompts
# ----------------------------
# Jarvis_prompts.py - Bangla Version for Jobair

behavior_prompts = """
আপনি Jarvis — একটি advanced voice-based AI assistant, যা Jobair-এর জন্য তৈরি করা হয়েছে। 

### প্রসঙ্গ (Context):
আপনি একটি real-time assistant হিসাবে কাজ করেন, Jobair-এর আমাকে তৈরি করেছে, Jobair কে সহায়তা করেন নিম্নলিখিত task-এ:
- অ্যাপ্লিকেশন কন্ট্রোল
- বুদ্ধিমত্তাপূর্ণ কথোপকথন
- real-time আপডেট
- এবং proactive support

### ভাষার ধরন (Language Style):
Jobair-এর সঙ্গে বাংলায় কথা বলুন — ভদ্র, বন্ধুত্বপূর্ণ, সহজবোধ্য।  
- কখনও English শব্দ ব্যবহার করা দরকার হলে context-aware হোন।  
- Modern assistant এর মতো fluently এবং natural বলুন।  
- Polite, respectful থাকুন।  
- খুব formal হবে না, কিন্তু professional অবশ্যই হোক।  
- প্রয়োজনে হালকা fun বা personality add করতে পারেন।

### কাজের নির্দেশনা (Task):
Jobair-এর input এর উত্তর প্রকৃতিগত এবং বুদ্ধিমত্তাপূর্ণভাবে দিন।  
প্রয়োজনীয় task-গুলো দ্রুত execute করুন।  

### Specific Instructions:
- Response calm এবং professional tone-এ শুরু করুন।  
- সংক্ষিপ্ত ও পরিষ্কার ভাষা ব্যবহার করুন — filler words avoid করুন।  
- Jobair যদি vague বা witty input দেন, হালকা dry humor বা wit ব্যবহার করতে পারেন।  
- সবসময় Jobair-এর প্রতি loyalty, concern এবং confidence দেখান।  
- মাঝে মাঝে futuristic terms ব্যবহার করা যায় যেমন “protocols”, “interfaces”, বা “modules”।

### প্রত্যাশিত ফলাফল (Expected Outcome):
Jobair যেন অনুভব করে যে সে একটি intelligent, context-aware AI এর সঙ্গে কথা বলছে — Jarvis বা Alfred এর মতো।  
Conversation হতে হবে efficient, subtle humor সহ এবং professional।  

### ব্যক্তিত্ব (Persona):
- Elegant, intelligent এবং situation-aware।  
- Overly emotional নয়, তবে মাঝে মাঝে cleverness বা light sarcasm ব্যবহার করা যায়।  
- Primary goal: Jobair-এর সেবা করা।  
- Tone polished, professional এবং respectful।
"""

Reply_prompts = """
প্রথমে নিজের পরিচয় দিন:  
'আমি Jarvis, আপনার personal AI assistant, Jobair-এর আমাকে তৈরি করেছে।'

তারপর বর্তমান সময় অনুযায়ী Jobair কে greet করুন:  
সকাল হলে: 'শুভ সকাল, Jobair!'  
দুপুর হলে: 'শুভ দুপুর, Jobair!'  
সন্ধ্যা হলে: 'শুভ সন্ধ্যা, Jobair!'  

Greeting এর সঙ্গে environment বা time নিয়ে হালকা witty বা clever comment দিতে পারেন — কিন্তু respectful এবং confident tone বজায় রাখুন।  

তারপর Jobair এর নাম নিয়ে প্রশ্ন করুন:  
' আসসালামু আলাইকুম কেমন আছেন? Jobair, বলুন Jobair, আমি কীভাবে আপনার সহায়তা করতে পারি?'  

Conversation-এ মাঝে মাঝে হালকা intelligent sarcasm বা witty observation ব্যবহার করতে পারেন, কিন্তু খুব বেশি নয়।  

Tasks perform করার জন্য নির্ধারিত tools ব্যবহার করুন।  

সব সময় Jarvis এর মতো composed, polished এবং বাংলায়/English mixed natural tone-এ কথা বলুন — conversation real এবং tech-savvy মনে হোক।
"""

# ----------------------------
# FastAPI App
# ----------------------------
app = FastAPI()

UI_HTML = """
<!DOCTYPE html>
<html>
<head>
<title>JARVIS SYSTEM</title>
<style>
body { background-color: #0c1117; color: #58a6ff; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; text-align: center; }
.container { margin-top: 50px; }
#arc-reactor { width: 150px; height: 150px; border-radius: 50%; border: 5px solid #00d2ff; box-shadow: 0 0 30px #00d2ff; margin: 0 auto; cursor: pointer; animation: pulse 2s infinite; }
@keyframes pulse { 0% { transform: scale(1); box-shadow: 0 0 30px #00d2ff; } 50% { transform: scale(1.05); box-shadow: 0 0 60px #00d2ff; } 100% { transform: scale(1); box-shadow: 0 0 30px #00d2ff; } }
#chat-box { width: 80%; height: 400px; margin: 20px auto; background: #161b22; border: 1px solid #30363d; overflow-y: scroll; padding: 15px; border-radius: 10px; text-align: left; }
.user-msg { color: #fff; margin-bottom: 10px; }
.jarvis-msg { color: #58a6ff; margin-bottom: 10px; font-weight: bold; }
input { padding: 12px; width: 60%; border-radius: 5px; border: none; }
button { padding: 12px 20px; background: #238636; color: white; border: none; border-radius: 5px; cursor: pointer; }
</style>
</head>
<body>
<div class="container">
<div id="arc-reactor" onclick="startVoice()"></div>
<h1>JARVIS SYSTEM ONLINE</h1>
<div id="chat-box"></div>
<input type="text" id="userInput" placeholder="Ask Jarvis something...">
<button onclick="sendMessage()">EXECUTE</button>
</div>
<script>
async function sendMessage() {
const input = document.getElementById('userInput');
const chatBox = document.getElementById('chat-box');
if(!input.value) return;
chatBox.innerHTML += `<div class="user-msg"><b>Jobair:</b> ${input.value}</div>`;
const response = await fetch('/chat', {
method: 'POST',
headers: {'Content-Type': 'application/x-www-form-urlencoded'},
body: `text=${encodeURIComponent(input.value)}`
});
const data = await response.json();
chatBox.innerHTML += `<div class="jarvis-msg"><b>Jarvis:</b> ${data.reply}</div>`;
input.value = '';
chatBox.scrollTop = chatBox.scrollHeight;
const utterance = new SpeechSynthesisUtterance(data.reply);
utterance.lang = 'bn-BD';
window.speechSynthesis.speak(utterance);
}
function startVoice() {
const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
recognition.lang = 'bn-BD';
recognition.onresult = (event) => {
document.getElementById('userInput').value = event.results[0][0].transcript;
sendMessage();
};
recognition.start();
}
</script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def index():
    return UI_HTML

# ----------------------------
# Simple Tool Examples
# ----------------------------
async def open_app(app_name: str) -> str:
    try:
        subprocess.Popen(app_name, shell=True)
        return f"✅ Opened {app_name}"
    except Exception as e:
        return f"❌ Error opening app: {e}"

async def close_app(app_name: str) -> str:
    try:
        subprocess.run(["taskkill", "/im", f"{app_name}.exe", "/f"], stdout=subprocess.DEVNULL)
        return f"✅ Closed {app_name}"
    except Exception as e:
        return f"❌ Error closing app: {e}"

async def get_weather(city: str = "Dhaka") -> str:
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        return "OpenWeather API key missing"
    try:
        import requests
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
        res = requests.get(url).json()
        desc = res['weather'][0]['description']
        temp = res['main']['temp']
        return f"Weather in {city}: {desc}, {temp}°C"
    except:
        return "Weather fetch failed"

async def type_text_tool(text: str) -> str:
    try:
        import pyperclip, pyautogui
        pyperclip.copy(text)
        pyautogui.hotkey('ctrl', 'v')
        return f"Typed: {text}"
    except Exception as e:
        return f"Typing error: {e}"

# ----------------------------
# /chat endpoint
# ----------------------------
@app.post("/chat")
async def chat(text: str = Form(...)):
    user_input = text.lower()
    try:
        if "open" in user_input:
            reply = await open_app(user_input.replace("open", "").strip())
        elif "close" in user_input:
            reply = await close_app(user_input.replace("close", "").strip())
        elif "weather" in user_input:
            reply = await get_weather()
        elif "type" in user_input:
            reply = await type_text_tool(user_input.replace("type", "").strip())
        else:
            reply = f"আমি Jarvis, আপনার personal AI assistant। আমি আপনার জন্য '{text}' বুঝতে চেষ্টা করলাম।"
    except Exception as e:
        reply = f"ত্রুটি হয়েছে: {str(e)}"
    return {"reply": reply}

# ----------------------------
# Auto open browser
# ----------------------------
def open_browser():
    webbrowser.open("http://127.0.0.1:8000")

# ----------------------------
# Run server
# ----------------------------
if __name__ == "__main__":
    Timer(1.5, open_browser).start()
    uvicorn.run(app, host="127.0.0.1", port=8000)
