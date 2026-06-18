from installer import check_installed

from workflow_optimizer import (
    build_capability_workflow
)


INTENT_MAP = {

    "subdomain": "subdomain_enum",

    "smb": "smb_enum",

    "active directory": "active_directory",

    "ad": "active_directory",

    "web": "web_enum",

    "http": "web_enum",

    "vulnerability": "web_enum",

    "nuclei": "web_enum"
}


def detect_category(task):

    task = task.lower()

    for keyword, category in INTENT_MAP.items():

        if keyword in task:

            return category

    return None


def build_dynamic_workflow(task):

    category = detect_category(
        task
    )

    if not category:

        return []

    workflow = build_capability_workflow(
        category
    )

    installed = []

    for tool in workflow:

        if check_installed(tool):

            installed.append(tool)

    return installed
