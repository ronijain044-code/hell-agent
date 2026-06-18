def recommend_tools(task):

    task = task.lower()

    recommendations = []

    if "subdomain" in task:

        recommendations.extend([
            "subfinder",
            "assetfinder",
            "amass"
        ])

    if "port" in task:

        recommendations.extend([
            "nmap"
        ])

    if "scan" in task:

        recommendations.extend([
            "nmap"
        ])

    if "web" in task:

        recommendations.extend([
            "httpx",
            "katana",
            "nuclei"
        ])

    if "vulnerability" in task:

        recommendations.extend([
            "nuclei"
        ])

    if (
        "directory" in task
        and "active directory" not in task
    ):

        recommendations.extend([
            "ffuf"
        ])

    if "smb" in task:

        recommendations.extend([
            "netexec",
            "enum4linux",
            "smbclient",
            "nmap"
        ])

    if "active directory" in task:

        recommendations.extend([
            "bloodhound",
            "netexec",
            "impacket"
        ])

    return list(
        dict.fromkeys(
            recommendations
        )
    )
