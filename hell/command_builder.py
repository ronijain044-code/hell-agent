import re
from tool_profiles import TOOLS


def extract_target(task):
    url = re.search(r'https?://[^\s]+', task)
    if url:
        return url.group(0)
    ip = re.search(r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})', task)
    if ip:
        return ip.group(1)
    domain = re.search(r'([a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.([a-zA-Z]{2,}))', task)
    if domain:
        return domain.group(0)
    return None


def is_web_target(target):
    if not target:
        return False
    return target.startswith("http")


def strip_url_scheme(target):
    """Remove http:// or https:// for tools that need bare host."""
    return re.sub(r'^https?://', '', target).rstrip('/')


def get_host(target):
    """Get just hostname/IP, no scheme, no path."""
    host = strip_url_scheme(target)
    host = host.split('/')[0]
    return host


def build_commands(task, workflow):
    target = extract_target(task)
    commands = []

    for tool in workflow:
        profile = TOOLS.get(tool)
        if not profile:
            continue

        modes = profile.get("modes", {})
        if not modes:
            continue

        web = is_web_target(target)

        if web:
            mode_keys = ["probe", "crawl", "default", "dir_fuzz", "enum"]
        else:
            mode_keys = ["service_scan", "smb", "enum", "basic", "default"]

        template = None
        for key in mode_keys:
            if key in modes:
                template = modes[key]
                break
        if not template:
            template = list(modes.values())[0]

        if not target:
            if "{target}" in template:
                continue

        if "{target}" in template:
            # Nmap and similar tools need bare IP/hostname
            if tool in ["nmap", "enum4linux", "smbclient", "netexec",
                       "ldapsearch", "ssh-audit", "nikto", "masscan"]:
                t = get_host(target) if target else ""
            else:
                t = target if target else ""

            cmd = template.replace("{target}", t)
        else:
            cmd = template

        commands.append(cmd)

    return commands
