from executor_v2 import run_command


def run_workflow(commands):

    results = []

    success = 0
    failed = 0

    for command in commands:

        print(f"\n[RUNNING] {command}")

        result = run_command(command)

        results.append(result)

        if result["success"]:
            success += 1
        else:
            failed += 1

    return {

        "executed": len(commands),

        "success": success,

        "failed": failed,

        "results": results
    }
