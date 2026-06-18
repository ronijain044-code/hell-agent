import re


def parse_capabilities(help_text):

    result = {

        "flags": [],
        "subcommands": []
    }

    lines = help_text.splitlines()

    for line in lines:

        line = line.strip()

        if not line:

            continue

        if line.startswith("-"):

            flag = line.split()[0]

            if flag not in result["flags"]:

                result["flags"].append(flag)

    matches = re.findall(
        r"\{([^}]*)\}",
        help_text
    )

    for match in matches:

        parts = match.split(",")

        for item in parts:

            item = item.strip()

            if len(item) < 40:

                result["subcommands"].append(item)

    result["subcommands"] = list(
        dict.fromkeys(
            result["subcommands"]
        )
    )

    return result
