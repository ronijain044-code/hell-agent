from tool_memory import load_memory


def tools_for_protocol(protocol):

    protocol = protocol.lower()

    memory = load_memory()

    results = []

    for tool, info in memory.items():

        protocols = info.get(
            "protocols",
            []
        )

        if protocol in protocols:

            results.append(tool)

    return results
