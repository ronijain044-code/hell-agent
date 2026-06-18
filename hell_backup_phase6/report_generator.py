def generate_report(task, workflow_data):

    report = []

    report.append(
        "\n=== EXECUTION REPORT ===\n"
    )

    report.append(
        f"Task: {task}"
    )

    report.append(
        f"Executed: {workflow_data['executed']}"
    )

    report.append(
        f"Success: {workflow_data['success']}"
    )

    report.append(
        f"Failed: {workflow_data['failed']}"
    )

    report.append(
        "\n=== COMMAND RESULTS ===\n"
    )

    for result in workflow_data["results"]:

        status = "SUCCESS"

        if not result["success"]:

            status = "FAILED"

        report.append(
            f"[{status}] {result['command']}"
        )

    return "\n".join(report)
