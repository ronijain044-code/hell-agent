from executor_v2 import run_command
from tool_scoring import register_success, register_failure


def extract_tool_name(command):
    parts = command.strip().split()
    if parts:
        return parts[0]
    return None


def run_workflow(commands, timeout=120):

    results = []
    success = 0
    failed = 0

    for command in commands:

        print(f"\n[RUNNING] {command}")

        result = run_command(command, timeout=timeout)

        results.append(result)

        tool = extract_tool_name(command)

        if tool:
            if result["success"]:
                register_success(tool)
            else:
                register_failure(tool)

        if result["success"]:
            success += 1
            print(f"[DONE] runtime: {result['runtime']}s")
        else:
            failed += 1
            print(f"[FAILED] {result['stderr'][:200]}")

    return {
        "executed": len(commands),
        "success": success,
        "failed": failed,
        "results": results
    }
