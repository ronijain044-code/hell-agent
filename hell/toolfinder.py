import re

KNOWN_TOOLS = [
    "nmap", "subfinder", "assetfinder", "amass", "httpx",
    "katana", "nuclei", "netexec", "enum4linux", "smbclient",
    "bloodhound", "impacket", "ffuf", "gobuster", "dirb",
    "nikto", "sqlmap", "hydra", "medusa", "john", "hashcat",
    "wfuzz", "feroxbuster", "masscan", "rustscan", "whatweb",
    "wafw00f", "testssl", "sslscan", "dnsrecon", "fierce",
    "theHarvester", "maltego", "recon-ng", "shodan", "censys",
    "ldapsearch", "rpcclient", "crackmapexec", "evil-winrm",
    "ssh-audit", "snmpwalk", "onesixtyone", "responder",
    "mitm6", "bettercap", "wireshark", "tcpdump", "burpsuite"
]


def extract_tools(text):
    text = text.lower()
    found = []
    for tool in KNOWN_TOOLS:
        if tool.lower() in text:
            if tool not in found:
                found.append(tool)
    return found
