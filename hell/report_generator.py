def generate_report(task, workflow_data):
    report = []
    report.append("\n=== HELL EXECUTION REPORT ===")
    report.append(f"Task: {task}")
    
    executed = workflow_data.get("executed", len(workflow_data.get("results", [])))
    success = workflow_data.get("success", 0)
    failed = workflow_data.get("failed", 0)
    
    report.append(f"Executed: {executed} | Success: {success} | Failed: {failed}")
    report.append("\n=== RESULTS ===")

    for result in workflow_data.get("results", []):
        status = "✅ SUCCESS" if result.get("success") else "❌ FAILED"
        report.append(f"\n{status} {result.get('command', 'Unknown')}")
        if result.get("stdout"):
            report.append(f"Output:\n{result['stdout'][:1500]}")
        if result.get("stderr"):
            report.append(f"Error:\n{result['stderr'][:800]}")

    return "\n".join(report)
