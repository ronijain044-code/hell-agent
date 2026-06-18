from workflow_builder import detect_category, build_dynamic_workflow
from installer import check_installed


def build_workflow(task):

    category = detect_category(task)

    workflow = build_dynamic_workflow(task)

    if not workflow:
        print(f"[WARN] No tools found for category: {category}")

    installed = []
    missing = []

    for tool in workflow:
        if check_installed(tool):
            installed.append(tool)
        else:
            missing.append(tool)

    return {
        "category": category,
        "recommended": workflow,
        "installed": installed,
        "missing": missing,
        "workflow": workflow
    }
