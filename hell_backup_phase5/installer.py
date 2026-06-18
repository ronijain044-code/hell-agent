COMMAND_DB = "/mnt/c/AI/Memory/all_commands.txt"

def check_installed(tool_name):

    try:

        with open(COMMAND_DB, "r") as f:

            commands = set(
                line.strip()
                for line in f
            )

        return tool_name in commands

    except:
        return False
