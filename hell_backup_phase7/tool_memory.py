import json
import os
import re

MEMORY_FILE = "/mnt/c/AI/Memory/tool_memory.json"


def load_memory():

    if not os.path.exists(MEMORY_FILE):

        return {}

    with open(
        MEMORY_FILE,
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)


def save_memory(data):

    with open(
        MEMORY_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            indent=2
        )


def learn_tool(tool, help_text):

    memory = load_memory()

    protocols = []

    match = re.search(
        r"\{([^}]*)\}",
        help_text
    )

    if match:

        protocols = [
            x.strip()
            for x in match.group(1).split(",")
        ]

    memory[tool] = {

        "protocols": protocols
    }

    save_memory(memory)

    return memory[tool]


def get_tool(tool):

    memory = load_memory()

    return memory.get(tool)
