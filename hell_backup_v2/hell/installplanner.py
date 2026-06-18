INSTALL_COMMANDS = {

    "nuclei":
        "go install github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest",

    "subfinder":
        "go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest",

    "httpx":
        "go install github.com/projectdiscovery/httpx/cmd/httpx@latest",

    "katana":
        "go install github.com/projectdiscovery/katana/cmd/katana@latest",

    "amass":
        "sudo apt install amass -y",

    "ffuf":
        "sudo apt install ffuf -y",

    "assetfinder":
        "go install github.com/tomnomnom/assetfinder@latest"
}


def get_install_plan(installed):

    plan = []

    for tool, exists in installed.items():

        if not exists:

            cmd = INSTALL_COMMANDS.get(tool)

            if cmd:

                plan.append({
                    "tool": tool,
                    "command": cmd
                })

    return plan
