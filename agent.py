from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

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

    response = client.chat.completions.create(
        model=os.getenv("MODEL_NAME"),
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": user_input},
        ],
        stream=True
    )

    print("Agent: ", end="", flush=True)
    for chunk in response:
        if chunk.choices:
            print(chunk.choices[0].delta.content or "", end="", flush=True)
    print()