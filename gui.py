import math
import os
import threading
import tkinter as tk
from tkinter import scrolledtext
from dotenv import load_dotenv
from google import genai
from google.genai import types
from tools import ALL_TOOLS
from agent import SYSTEM_INSTRUCTION

load_dotenv()


class SiriAssistantGUI:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key or api_key == "your_api_key_here":
            raise RuntimeError("GEMINI_API_KEY is not set in .env")

        self.client = genai.Client(api_key=api_key)
        self.chat = self.client.chats.create(
            model="gemini-2.5-flash",
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                tools=ALL_TOOLS,
            ),
        )

        self.root = tk.Tk()
        self.root.title("My AI Assistant")
        self.root.geometry("520x680")
        self.root.configure(bg="#0f0f1a")
        self.root.attributes("-topmost", True)

        self.state = "idle"  # idle | listening | thinking
        self.phase = 0.0

        # Animated Siri-style Orb Visualization
        self.orb_canvas = tk.Canvas(
            self.root,
            height=130,
            bg="#0f0f1a",
            highlightthickness=0,
        )
        self.orb_canvas.pack(fill=tk.X, pady=(10, 0))
        self.status_label = tk.Label(
            self.root,
            text="✦ SYSTEM AI READY",
            font=("Segoe UI", 9, "bold"),
            bg="#0f0f1a",
            fg="#89b4fa",
        )
        self.status_label.pack(pady=(0, 6))
        self._animate_orb()

        # Chat display
        self.chat_box = scrolledtext.ScrolledText(
            self.root,
            wrap=tk.WORD,
            font=("Segoe UI", 10),
            bg="#1e1e2e",
            fg="#cdd6f4",
            insertbackground="#cdd6f4",
            relief=tk.FLAT,
            padx=12,
            pady=10,
            state=tk.DISABLED,
        )
        self.chat_box.pack(fill=tk.BOTH, expand=True, padx=8, pady=(8, 4))

        # Input frame
        input_frame = tk.Frame(self.root, bg="#181825", pady=8, padx=8)
        input_frame.pack(fill=tk.X)

        self.entry = tk.Entry(
            input_frame,
            font=("Segoe UI", 11),
            bg="#313244",
            fg="#cdd6f4",
            insertbackground="#cdd6f4",
            relief=tk.FLAT,
        )
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8, padx=(0, 8))
        self.entry.bind("<Return>", lambda e: self.send_message())
        self.entry.focus_set()

        self.send_btn = tk.Button(
            input_frame,
            text="Send",
            font=("Segoe UI", 10, "bold"),
            bg="#89b4fa",
            fg="#11111b",
            relief=tk.FLAT,
            padx=14,
            pady=6,
            command=self.send_message,
        )
        self.send_btn.pack(side=tk.RIGHT)

        self.mic_btn = tk.Button(
            input_frame,
            text="🎤",
            font=("Segoe UI", 11),
            bg="#313244",
            fg="#cdd6f4",
            relief=tk.FLAT,
            padx=10,
            pady=6,
            command=self.listen_voice,
        )
        self.mic_btn.pack(side=tk.RIGHT, padx=(0, 6))

        self._setup_hotkey()
        self._append("AI", "Ready! Press Alt+Space anytime to toggle. Ask me to play songs, open apps, or run tasks.")

    def _setup_hotkey(self):
        try:
            import keyboard
            keyboard.add_hotkey("alt+space", lambda: self.root.after(0, self.toggle_window))
        except Exception:
            pass

    def toggle_window(self):
        if self.root.state() == "withdrawn":
            self.root.deiconify()
            self.root.lift()
            self.entry.focus_set()
        else:
            self.root.withdraw()

    def listen_voice(self):
        self.mic_btn.configure(state=tk.DISABLED, text="...")
        self._set_state("listening", "✦ LISTENING...")
        def worker():
            try:
                import speech_recognition as sr
                r = sr.Recognizer()
                with sr.Microphone() as source:
                    audio = r.listen(source, timeout=5, phrase_time_limit=10)
                text = r.recognize_google(audio)
                self.root.after(0, lambda: self._on_voice(text))
            except Exception as e:
                self.root.after(0, lambda: self._on_voice_error(str(e)))
        threading.Thread(target=worker, daemon=True).start()

    def _on_voice(self, text: str):
        self.mic_btn.configure(state=tk.NORMAL, text="🎤")
        self.entry.delete(0, tk.END)
        self.entry.insert(0, text)
        self.send_message()

    def _on_voice_error(self, err: str):
        self.mic_btn.configure(state=tk.NORMAL, text="🎤")
        self._set_state("idle", "✦ SYSTEM AI READY")
        self._append("System", f"Voice input unavailable: {err}")

    def _animate_orb(self):
        self.orb_canvas.delete("all")
        w = self.orb_canvas.winfo_width() or 520
        cx, cy = w // 2, 65

        speed = {"idle": 0.06, "listening": 0.18, "thinking": 0.14}[self.state]
        self.phase += speed

        colors = {
            "idle": ("#3b82f6", "#6366f1", "#8b5cf6"),
            "listening": ("#ec4899", "#f43f5e", "#a855f7"),
            "thinking": ("#06b6d4", "#3b82f6", "#10b981"),
        }[self.state]

        for i, color in enumerate(colors):
            r = 26 + i * 10 + math.sin(self.phase + i * 1.1) * (8 if self.state != "idle" else 4)
            self.orb_canvas.create_oval(
                cx - r, cy - r, cx + r, cy + r,
                outline=color,
                width=2.5 - i * 0.5,
            )

        core_r = 16 + math.sin(self.phase * 1.5) * 3
        self.orb_canvas.create_oval(
            cx - core_r, cy - core_r, cx + core_r, cy + core_r,
            fill=colors[0],
            outline="",
        )
        self.root.after(30, self._animate_orb)

    def _set_state(self, state: str, label: str):
        self.state = state
        self.status_label.configure(text=label)

    def _append(self, sender: str, text: str):
        self.chat_box.configure(state=tk.NORMAL)
        self.chat_box.insert(tk.END, f"{sender}: {text}\n\n")
        self.chat_box.configure(state=tk.DISABLED)
        self.chat_box.see(tk.END)

    def send_message(self):
        user_text = self.entry.get().strip()
        if not user_text:
            return
        self.entry.delete(0, tk.END)
        self._append("You", user_text)
        self.send_btn.configure(state=tk.DISABLED, text="...")
        self._set_state("thinking", "✦ THINKING...")

        def worker():
            try:
                response = self.chat.send_message(user_text)
                reply = response.text or "(done)"
            except Exception as e:
                reply = f"[Error] {e}"
            self.root.after(0, lambda: self._on_reply(reply))

        threading.Thread(target=worker, daemon=True).start()

    def _on_reply(self, reply: str):
        self._append("AI", reply)
        self.send_btn.configure(state=tk.NORMAL, text="Send")
        self._set_state("idle", "✦ SYSTEM AI READY")

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    SiriAssistantGUI().run()
