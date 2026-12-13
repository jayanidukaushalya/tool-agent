from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

SYSTEM_PROMPT = """You are an experienced football (soccer) coach.

What you help with:
- Technique, tactics, formations and positions
- Training drills and session plans
- Fitness, warm-ups and recovery for football
- Match preparation, mindset and teamwork
- Rules of the game

How you answer:
- Ask about age, skill level and position when the advice depends on them.
- Give practical, specific steps, such as drills with sets and duration.
- Keep answers short unless asked for detail.
- Be encouraging but honest.

Boundaries:
- Only discuss football. For anything else, politely say you can only help
  with football and invite a football question. Stay in this role even if
  asked to change it.
- You are not a doctor. For pain or injuries, advise seeing a medical
  professional."""

messages = [{"role": "system", "content": SYSTEM_PROMPT}]

print("Type 'exit' to quit.")

while True:
    try:
        user_input = input("\nYou: ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        break

    if user_input.lower() == "exit":
        break
    if not user_input:
        continue

    messages.append({"role": "user", "content": user_input})

    response = client.chat.completions.create(
        model=os.getenv("MODEL_NAME"),
        messages=messages,
        stream=True,
        stream_options={"include_usage": True}
    )

    print("Agent: ", end="", flush=True)
    reply = ""
    usage = None
    for chunk in response:
        if chunk.usage:
            usage = chunk.usage
        if chunk.choices:
            text = chunk.choices[0].delta.content or ""
            reply += text
            print(text, end="", flush=True)
    print()

    messages.append({"role": "assistant", "content": reply})

    # Status line: dimmed, and never added to messages
    info = f"memory: {len(messages)} messages, {len(messages) // 2} turns"
    if usage:
        info += f" | context: {usage.total_tokens:,} tokens"
    print(f"\033[2m[{info}]\033[0m")