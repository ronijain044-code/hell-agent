TOOL_CAPABILITIES = {

    "subfinder": [
        "subdomain_discovery"
    ],

    "assetfinder": [
        "subdomain_discovery"
    ],

    "amass": [
        "subdomain_discovery"
    ],

    "httpx": [
        "http_probe",
        "tech_detection"
    ],

    "katana": [
        "crawl",
        "endpoint_discovery"
    ],

    "nuclei": [
        "template_scan"
    ],

    "nmap": [
        "host_discovery",
        "service_detection"
    ],

    "netexec": [
        "smb_enum"
    ],

    "enum4linux": [
        "smb_enum"
    ],

    "smbclient": [
        "smb_enum"
    ],

    "bloodhound": [
        "directory_mapping"
    ],

    "impacket": [
        "directory_operations"
    ]
}


def get_capabilities(tool):

    return TOOL_CAPABILITIES.get(
        tool,
        []
    )


def tools_for_capability(capability):

    results = []

    for tool, caps in TOOL_CAPABILITIES.items():

        if capability in caps:

            results.append(tool)

    return results
