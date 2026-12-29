# Amy AI — Chat Assistant & AI Agent

Amy AI is a local-first personal AI assistant and agent project, designed to combine conversational AI with task-oriented automation while keeping personal data under the user's control.

## Development video

[**▶ Watch the Amy AI development journey (40 seconds, Full HD)**](https://www.twitch.tv/videos/2972581371)

A fast-paced, prerecorded showcase of the broader Amy AI desktop project: real Visual Studio Code footage, selected development milestones, and the current desktop interface. This video demonstrates the wider project, not features shipped in this curated public repository.

## How Amy AI works

1. **Chat:** The application sends text prompts and recent conversation context to a local language model through Ollama (Qwen3 8B by default).
2. **Memory:** SQLite stores conversations locally, allowing the assistant to reuse recent context.
3. **Voice:** Optional recording, speech-to-text and text-to-speech modules provide the foundation for voice interaction.
4. **Agent:** The broader desktop project is designed to extend chat into practical tasks through tools, integrations and automation.

## Interactive chat preview

The following is an illustrative conversation using fictional inputs. It shows the format of the public command-line demo; exact model responses vary.

```text
Amy AI | Type /quit to exit.
You: I am learning computer networking.
Amy: Great! We can explore IP addressing, routing and switching.
You: Give me a practical VLAN exercise.
Amy: Start with two VLANs on a switch and assign a PC to each.
You: What subject are we studying?
Amy: Computer networking, with a focus on VLANs.
You: /quit
```

The latest messages are loaded into the next model request, so Amy can respond in context. No existing conversations are distributed with the code.

### System workflow

```mermaid
flowchart LR
    U["User prompt"] --> A["Amy AI chat"]
    A --> L["Local Ollama model"]
    M[("Local SQLite memory")] -->|"Recent messages"| A
    L --> R["AI response"]
    R --> U
    R -->|"Save reply"| M
    A -->|"Save prompt"| M
    A -.->|"Private project scope"| T["Agent tools and automation"]
```

Solid connections represent the published chat demo. The dashed connection represents the wider agent project, whose task-execution components are not included in this release.

## Public showcase vs. full desktop project

| Capability | Published source showcase |
| --- | --- |
| Local AI text chat | Included: command-line demonstration |
| Local conversation history | Included: fresh SQLite database |
| Audio recording, speech recognition and speech synthesis | Optional source modules included |
| Image storage utilities | Included |
| Graphical desktop interface | Not included |
| Agent tool execution, remote control and account integrations | Not included |

This repository is a curated public demonstration of the architecture and selected components, not the full private desktop assistant or an autonomous agent ready to execute tasks.

## Run locally

Install Python and Ollama, then run:

```sh
python -m venv .venv
# Activate the environment (Windows: .venv\Scripts\activate)
pip install -r requirements.txt
ollama pull qwen3:8b
python app.py
```

Use `--model` to select another locally installed model. Optional speech modules require `requirements-voice.txt` and separately installed FFmpeg/Piper dependencies.

## Privacy

No pre-existing databases, chat history, profile data, credentials, logs, recordings, private configuration, model binaries, or original Git history are included. The demo creates a fresh local SQLite database when used. Generated local data is ignored by Git.

## Architecture

```text
app.py -> local Ollama -> language model
       -> memory/history.py -> memory/database.py -> SQLite
core/images.py -> local image storage
voice/ -> optional local audio utilities
```
