import re


def extract_target(task):

    ip_match = re.search(
        r"(\d+\.\d+\.\d+\.\d+)",
        task
    )

    if ip_match:
        return ip_match.group(1)

    domain_match = re.search(
        r"([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})",
        task
    )

    if domain_match:
        return domain_match.group(1)

    return None


def build_commands(task, workflow):

    target = extract_target(task)

    commands = []

    for tool in workflow:

        if tool == "nmap":

            if target:

                commands.append(
                    f"nmap -sV {target}"
                )

        elif tool == "subfinder":

            if target:

                commands.append(
                    f"subfinder -d {target}"
                )

        elif tool == "httpx":

            if target:

                commands.append(
                    f"httpx -u {target}"
                )

        elif tool == "nuclei":

            if target:

                commands.append(
                    f"nuclei -u {target}"
                )

        elif tool == "ffuf":

            if target:

                commands.append(
                    f"ffuf -u http://{target}/FUZZ -w /usr/share/seclists/Discovery/Web-Content/common.txt"
                )

        elif tool == "netexec":

            if target:

                commands.append(
                    f"netexec smb {target}"
                )

        elif tool == "enum4linux":

            if target:

                commands.append(
                    f"enum4linux -a {target}"
                )

        elif tool == "smbclient":

            if target:

                commands.append(
                    f"smbclient -L //{target} -N"
                )

    return commands
