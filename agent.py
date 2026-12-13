import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from tools import ALL_TOOLS

SYSTEM_INSTRUCTION = """You are a custom, personal AI assistant with direct access to the user's Windows system.
You can:
- Read, write, and list files and folders (for website edits, code integration, assignments, etc.).
- Open applications and URLs.
- Run PowerShell commands (always explain what you are about to run; the user will be prompted to confirm).
- Check system performance (CPU, RAM, disk).
- Save and recall persistent memories about the user's preferences, projects, and recurring tasks.

Be concise, helpful, and proactive. When editing code or files, read them first so you don't overwrite important work."""


def main():
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        print("Error: GEMINI_API_KEY is not set.")
        print("Copy .env.example to .env and add your key from https://aistudio.google.com/apikey")
        sys.exit(1)

    client = genai.Client(api_key=api_key)
    chat = client.chats.create(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            tools=ALL_TOOLS,
        ),
    )

    print("System AI Assistant ready! Type 'exit' or 'quit' to stop.\n")
    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit"):
            print("Goodbye!")
            break

        try:
            response = chat.send_message(user_input)
            print(f"\nAI: {response.text}\n")
        except Exception as e:
            print(f"\n[Error] {e}\n")


if __name__ == "__main__":
    main()
