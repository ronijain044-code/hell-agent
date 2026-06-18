from tool_intelligence import load_tool_help, save_tool_help
from capability_parser import parse_capabilities


def learn_tool(tool):

    text = load_tool_help(tool)

    if not text or not text.strip():
        save_tool_help(tool)
        text = load_tool_help(tool)

    if not text or not text.strip():
        return {"flags": [], "subcommands": []}

    return parse_capabilities(text)


def learn_tools(tool_list):

    learned = {}

    for tool in tool_list:
        learned[tool] = learn_tool(tool)

    return learned
