# PromptTyper

PromptTyper is a lightweight Windows desktop app that lets you insert predefined prompts anywhere using global keyboard shortcuts. It runs in the system tray and is optimized for AI prompt workflows.

## Features
- Global hotkeys (works in any app)
- Background tray app
- Prompt Manager UI (no manual JSON editing)
- Auto‑reload on save
- Safe typing delays
- Shift+Enter for newlines (prevents auto‑submit)
- Basic safety check for password/login windows

## Project Structure
- `main.py` — app bootstrap
- `keyboard_listener.py` — global shortcut registration
- `typer_engine.py` — queued typing engine
- `prompt_loader.py` — prompt storage + auto‑reload
- `tray_app.py` — tray menu
- `prompt_manager.py` — GUI prompt editor
- `prompts.json` — default prompts (copied to user data on first run)

## Requirements
- Windows
- Python 3.10+

## Setup
```powershell
cd C:\Users\LENOVO\AppData\Roaming\espanso\config\text_automation_tool
python -m venv .venv
.venv\Scripts\activate
