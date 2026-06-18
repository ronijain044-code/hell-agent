from knowledge import search_knowledge
from toolfinder import extract_tools
from toolmap import get_known_tools

from installer import check_installed
from installplanner import get_install_plan

from tasks import task_to_command

from workflow_engine import build_workflow
from command_builder import build_commands


def create_plan(task):

    knowledge = search_knowledge(task)

    tools = extract_tools(knowledge)

    known_tools = get_known_tools(task)

    installed = {}

    for tool in known_tools:

        installed[tool] = check_installed(tool)

    install_plan = get_install_plan(installed)

    command = task_to_command(task)

    workflow_data = build_workflow(task)

    workflow = workflow_data["workflow"]

    commands = build_commands(
        task,
        workflow
    )

    return {

        "task": task,

        "command": command,

        "workflow": workflow,

        "commands": commands,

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

            "Build workflow",

            "Build commands",

            "Generate report"
        ]
    }
