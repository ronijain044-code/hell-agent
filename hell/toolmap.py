from tool_registry import (
    tool_exists
)

STOP_WORDS = {

    "use",
    "run",
    "launch",
    "start",
    "execute",
    "scan",
    "find",
    "search",
    "enumerate",
    "show",
    "get",
    "perform",
    "do",
    "with",
    "using",
    "the",
    "a",
    "an",
    "on",
    "for",
    "of",
    "to"
}


def get_known_tools(task):

    task = task.lower()

    tools = []

    words = task.split()

    for word in words:

        if word in STOP_WORDS:
            continue

        if tool_exists(word):

            tools.append(word)

    return sorted(
        list(set(tools))
    )
