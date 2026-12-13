# Custom System AI Agent

A custom, personalised AI assistant for Windows with full system access: file management, app/URL launching, terminal command execution (with safety confirmation), system monitoring, and persistent memory.

## Setup

1. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

2. **Set your API key:**
   Copy `.env.example` to `.env` and paste your Gemini API key:
   ```powershell
   copy .env.example .env
   ```

3. **Run the assistant:**
   ```powershell
   python agent.py
   ```
