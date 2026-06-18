import os
import subprocess

MEMORY_DIR = "/mnt/c/AI/Memory/tool_docs"


def get_tool_help(tool):

    try:

        result = subprocess.run(
            f"{tool} --help",
            shell=True,
            capture_output=True,
            text=True,
            timeout=15
        )

        output = result.stdout
        if not output:
            output = result.stderr

        return output or ""

    except Exception as e:
        return ""


def get_tool_version(tool):

    try:

        result = subprocess.run(
            f"{tool} --version",
            shell=True,
            capture_output=True,
            text=True,
            timeout=10
        )

        output = result.stdout
        if not output:
            output = result.stderr

        return output or ""

    except Exception as e:
        return ""


def save_tool_help(tool):

    os.makedirs(MEMORY_DIR, exist_ok=True)

    help_text = get_tool_help(tool)

    path = f"{MEMORY_DIR}/{tool}.txt"

    with open(path, "w", encoding="utf-8") as f:
        f.write(help_text)

    return path


def load_tool_help(tool):

    path = f"{MEMORY_DIR}/{tool}.txt"

    if not os.path.exists(path):
        save_tool_help(tool)

    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""
