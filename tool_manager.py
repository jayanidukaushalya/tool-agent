"""Load the tools in the tools/ folder and run them.

To add a tool, create tools/<tool_name>.py with:

    DESCRIPTION = "What the tool does, so the model knows when to use it."
    PARAMETERS = {...}   # its arguments as JSON Schema; leave out if none

    def run(...):        # the code; its return value goes back to the model
        ...

The file name becomes the tool name. To remove a tool, delete its file or
rename it to start with "_". Restart the agent after either change.
"""

import importlib
import json
import pkgutil

import tools


def load_tools():
    """Import every tool file and return {name: (definition, function)}."""
    loaded = {}
    for info in pkgutil.iter_modules(tools.__path__):
        name = info.name
        if name.startswith("_"):
            continue
        try:
            module = importlib.import_module(f"tools.{name}")
            definition = {
                "type": "function",
                "function": {
                    "name": name,
                    "description": module.DESCRIPTION,
                    "parameters": getattr(
                        module, "PARAMETERS", {"type": "object", "properties": {}}
                    ),
                },
            }
            loaded[name] = (definition, module.run)
        except Exception as error:
            # One broken tool should not stop the agent from starting
            print(f"Skipped tool '{name}': {error}")
    return loaded


LOADED = load_tools()

# Descriptions sent to the model, in the Chat Completions "tools" format
TOOLS = [definition for definition, _ in LOADED.values()]


def run_tool(name, arguments):
    """Run a tool call from the model and return the result as text.

    arguments is the JSON string the model sends. Errors are returned as text
    so the model can read them and try again.
    """
    if name not in LOADED:
        return f"Error: unknown tool '{name}'"
    try:
        _, function = LOADED[name]
        return str(function(**json.loads(arguments or "{}")))
    except Exception as error:
        return f"Error: {error}"


if __name__ == "__main__":
    for name, (definition, _) in LOADED.items():
        print(f"{name}: {definition['function']['description']}")
