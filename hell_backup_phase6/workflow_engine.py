from tool_recommender import recommend_tools
from installer import check_installed


def build_workflow(task):

    tools = recommend_tools(task)

    installed = []
    missing = []

    for tool in tools:

        if check_installed(tool):

            installed.append(tool)

        else:

            missing.append(tool)

    workflow = []

    if "subdomain" in task.lower():

        workflow = [
            "subfinder",
            "assetfinder",
            "amass"
        ]

    elif "smb" in task.lower():

        workflow = [
            "nmap",
            "netexec",
            "enum4linux",
            "smbclient"
        ]

    elif "active directory" in task.lower():

        workflow = [
            "netexec",
            "bloodhound",
            "impacket"
        ]

    elif "web" in task.lower():

        workflow = [
            "httpx",
            "katana",
            "nuclei"
        ]

    return {

        "recommended": tools,

        "installed": installed,

        "missing": missing,

        "workflow": workflow
    }
