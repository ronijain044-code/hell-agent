def get_known_tools(task):

    task = task.lower()

    if "subdomain" in task:
        return [
            "subfinder",
            "amass",
            "assetfinder"
        ]

    if "nuclei" in task:
        return [
            "nuclei"
        ]

    if "burp" in task:
        return [
            "burpsuite"
        ]

    if "windows" in task:
        return [
            "nmap",
            "crackmapexec"
        ]

    return []
