from openai import OpenAI
from dotenv import load_dotenv
import os
import time
from tool_manager import TOOLS, run_tool
from select_menu import select

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

SYSTEM_PROMPT = """You are a tool manager. You help the user get things done with your tools.

How you work:
- Pick the right tool for the request and use it. Never make up a result
  that a tool can give you.
- If a request needs several tools, use all of them.
- Ask only when you are missing something you cannot sensibly default.
- Report the result directly and keep it short.
- If a tool returns an error, explain it in plain words.
- If no tool fits, say so and list what you can do. You may still answer
  simple questions about how to use your tools."""

# Stops the model from calling tools forever
MAX_TOOL_ROUNDS = 5

# How much the model thinks before answering: menu label -> API value
REASONING_LEVELS = {
    "none": "none",
    "low": "low",
    "medium": "medium",
    "high": "high",
    "extra high": "xhigh",
    "max": "max"
}
reasoning_effort = "medium"

messages = [{"role": "system", "content": SYSTEM_PROMPT}]


def stream_response():
    """Get one model response, printing its text as it arrives.

    Returns the text, the tool calls the model asked for and the token usage.
    """
    response = client.chat.completions.create(
        model=os.getenv("MODEL_NAME"),
        messages=messages,
        tools=TOOLS,
        reasoning_effort=reasoning_effort,
        stream=True,
        stream_options={"include_usage": True}
    )

    reply = ""
    tool_calls = {}
    usage = None
    for chunk in response:
        if chunk.usage:
            usage = chunk.usage
        if not chunk.choices:
            continue
        delta = chunk.choices[0].delta

        if delta.content:
            if not reply:
                print("Agent: ", end="")
            reply += delta.content
            print(delta.content, end="", flush=True)

        # A tool call arrives in pieces, so join the pieces by their index
        for part in delta.tool_calls or []:
            call = tool_calls.setdefault(part.index, {
                "id": "",
                "type": "function",
                "function": {"name": "", "arguments": ""}
            })
            if part.id:
                call["id"] = part.id
            if part.function:
                if part.function.name:
                    call["function"]["name"] = part.function.name
                call["function"]["arguments"] += part.function.arguments or ""

    if reply:
        print()
    return reply, list(tool_calls.values()), usage


def choose_reasoning():
    """Show a menu to pick the reasoning level."""
    global reasoning_effort
    labels = list(REASONING_LEVELS)
    values = list(REASONING_LEVELS.values())
    choice = select(labels, current=values.index(reasoning_effort))
    if choice is not None:
        reasoning_effort = values[choice]
        print(f"Reasoning: {labels[choice]}")


def chat():
    """Read messages and answer them until the user types exit."""
    while True:
        user_input = input("\nYou: ").strip()

        if user_input.lower() == "exit":
            break
        if not user_input:
            continue
        if user_input == "/think":
            choose_reasoning()
            continue

        turn_start = len(messages)
        messages.append({"role": "user", "content": user_input})
        started = time.perf_counter()

        try:
            # Run tools and send back the results until the model answers in text
            for _ in range(MAX_TOOL_ROUNDS):
                reply, tool_calls, usage = stream_response()
                if not tool_calls:
                    messages.append({"role": "assistant", "content": reply})
                    break

                messages.append({
                    "role": "assistant",
                    "content": reply,
                    "tool_calls": tool_calls
                })
                for call in tool_calls:
                    name = call["function"]["name"]
                    print(f"\033[2m[tool: {name}]\033[0m")
                    messages.append({
                        "role": "tool",
                        "tool_call_id": call["id"],
                        "content": run_tool(name, call["function"]["arguments"])
                    })
            else:
                reply = "Sorry, I couldn't finish that."
                print(f"Agent: {reply}")
                messages.append({"role": "assistant", "content": reply})
        except Exception as error:
            # Forget the failed turn so the chat can carry on
            del messages[turn_start:]
            print(f"\nSorry, something went wrong: {error}")
            continue

        # Status line: dimmed, and never added to messages
        turns = sum(message["role"] == "user" for message in messages)
        info = f"memory: {len(messages)} messages, {turns} turns"
        if usage:
            info += f" | context: {usage.total_tokens:,} tokens"
        info += f" | time: {time.perf_counter() - started:.1f}s"
        print(f"\033[2m[{info}]\033[0m")


print("Type 'exit' to quit, '/think' to set reasoning.")

try:
    chat()
except (KeyboardInterrupt, EOFError):
    # Ctrl+C or Ctrl+D: leave quietly instead of showing a traceback
    print()
