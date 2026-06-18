from knowledge import search_knowledge
from toolfinder import extract_tools
from toolmap import get_known_tools
from installer import check_installed
from installplanner import get_install_plan
from tasks import task_to_command


def create_plan(task):

    knowledge = search_knowledge(task)

    tools = extract_tools(knowledge)

    known_tools = get_known_tools(task)

    installed = {}

    for tool in known_tools:

        installed[tool] = check_installed(tool)

    install_plan = get_install_plan(installed)

    command = task_to_command(task)

    return {

        "task": task,

        "command": command,

        "knowledge": knowledge,

        "tools": tools,

        "installed": installed,

        "install_plan": install_plan,

        "steps": [

            "Understand task",

            "Search knowledge",

            "Extract tools",

            "Check installations",

            "Generate install plan",

            "Prepare execution",

            "Generate report"
        ]
    }
