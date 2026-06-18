from tool_intelligence import load_tool_help

from capability_parser import (
    parse_capabilities
)


def learn_tool(tool):

    try:

        text = load_tool_help(tool)

        return parse_capabilities(text)

    except Exception:

        return {

            "flags": [],

            "subcommands": []
        }


def learn_tools(tool_list):

    learned = {}

    for tool in tool_list:

        learned[tool] = learn_tool(tool)

    return learned
