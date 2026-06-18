import re


def detect_intent(task):

    task = task.lower()

    if "subdomain" in task:

        return "subdomain_enum"

    if "port scan" in task:

        return "port_scan"

    if "scan" in task:

        return "port_scan"

    if "directory" in task:

        return "dir_fuzz"

    if "fuzz" in task:

        return "dir_fuzz"

    if "vulnerability" in task:

        return "vuln_scan"

    if "nuclei" in task:

        return "vuln_scan"

    if "http" in task:

        return "http_probe"

    return None


def extract_target(task):

    ip = re.search(
        r"(\d+\.\d+\.\d+\.\d+)",
        task
    )

    if ip:

        return ip.group(1)

    domain = re.search(
        r"([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})",
        task
    )

    if domain:

        return domain.group(1)

    return None
