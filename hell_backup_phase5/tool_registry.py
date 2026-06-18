import os

COMMAND_DB = "/mnt/c/AI/Memory/all_commands.txt"


def load_tools():

    if not os.path.exists(COMMAND_DB):

        return []

    with open(
        COMMAND_DB,
        "r",
        encoding="utf-8",
        errors="ignore"
    ) as f:

        return [
            line.strip()
            for line in f
            if line.strip()
        ]


def tool_exists(tool):

    tools = load_tools()

    return tool in tools


def search_tools(keyword):

    keyword = keyword.lower()

    results = []

    for tool in load_tools():

        if keyword in tool.lower():

            results.append(tool)

    return results[:100]
