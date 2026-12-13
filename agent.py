from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

messages = [{"role": "system", "content": "You are a helpful assistant."}]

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
        stream=True
    )

    print("Agent: ", end="", flush=True)
    reply = ""
    for chunk in response:
        if chunk.choices:
            text = chunk.choices[0].delta.content or ""
            reply += text
            print(text, end="", flush=True)
    print()

    messages.append({"role": "assistant", "content": reply})