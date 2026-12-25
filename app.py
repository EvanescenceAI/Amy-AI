"""Public local-only version of Amy AI."""
import argparse
from memory.history import create_chat, get_messages, save_message

def main():
    parser = argparse.ArgumentParser(description="Amy AI public chat demo")
    parser.add_argument("--model", default="qwen3:8b")
    args = parser.parse_args()
    import ollama
    chat = create_chat("Local demo")
    print("Amy AI | Type /quit to exit.")
    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if question in ("/quit", "/exit"):
            break
        if not question:
            continue
        messages = [{"role":"system","content":"You are Amy, a helpful local AI assistant."}]
        messages.extend({"role":r,"content":c} for r,c in get_messages(chat,20))
        messages.append({"role":"user","content":question})
        try:
            answer=ollama.Client(host="http://127.0.0.1:11434").chat(model=args.model,messages=messages).message.content or ""
        except Exception as exc:
            print("Local model unavailable:",exc)
            continue
        save_message(chat,"user",question)
        save_message(chat,"assistant",answer)
        print("Amy:",answer)

if __name__ == "__main__":
    main()
