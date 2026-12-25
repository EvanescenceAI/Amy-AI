# Amy AI | Local AI Assistant

A curated public source showcase from the Amy AI desktop assistant project, featuring local language models, chat persistence, speech and image utilities.

## What's included

- A portable command-line chat demonstration using Ollama (Qwen3 8B by default).
- Original SQLite/SQLAlchemy chat history, database schema and migration code.
- Original optional audio recording, speech recognition, text-to-speech and image utilities.

This is a curated public demonstration, not the full private desktop application. Its private UI, remote-control features, account integrations and personal automations are excluded.

## Run locally

Install Python and Ollama, then run:

    python -m venv .venv
    # Activate the environment (Windows: .venv\\Scripts\\activate)
    pip install -r requirements.txt
    ollama pull qwen3:8b
    python app.py

Use --model to select a locally installed model. Optional speech components require requirements-voice.txt and separately installed local FFmpeg/Piper dependencies.

## Privacy

No pre-existing database, chat history, profile data, credentials, log, recording, configuration, private files, model binaries, or original Git history are included. The app creates a fresh local SQLite database when used. Generated local data is ignored by Git.

## Architecture

    app.py -> local Ollama
           -> memory/history.py -> memory/database.py -> SQLite
    core/images.py -> local image storage
    voice/ -> optional local audio utilities

