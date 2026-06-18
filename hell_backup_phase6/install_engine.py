import subprocess

from tool_profiles import TOOLS


def get_install_plan(tool):

    if tool not in TOOLS:

        return []

    return TOOLS[tool]["install"]


def verify_tool(tool):

    if tool not in TOOLS:

        return False

    cmd = TOOLS[tool]["verify"]

    try:

        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True
        )

        return result.returncode == 0

    except Exception:

        return False


def install_tool(tool):

    if tool not in TOOLS:

        return "[UNKNOWN TOOL]"

    plan = get_install_plan(tool)

    print("\nINSTALL PLAN\n")

    for step in plan:

        print(step)

    answer = input(
        "\nProceed? [Y/n] "
    ).strip().lower()

    if answer not in ["", "y", "yes"]:

        return "[CANCELLED]"

    for step in plan:

        print(f"\n[RUNNING] {step}")

        subprocess.run(
            step,
            shell=True
        )

    if verify_tool(tool):

        return "[SUCCESS]"

    return "[FAILED]"
