from knowledge_manager import (
    list_repos,
    update_all
)

from repo_manager import (
    add_repo
)

from memory_engine import (
    get_history,
    get_findings,
    get_recommendations
)


def route_command(user_input):

    user_input = user_input.strip()

    if user_input == "list repos":

        return "\n".join(
            list_repos()
        )

    if user_input == "update knowledge":

        return "\n".join(
            update_all()
        )

    if user_input == "history":

        history = get_history()

        if not history:

            return "No history"

        return "\n".join(history)

    if user_input == "findings":

        findings = get_findings()

        if not findings:

            return "No findings"

        return "\n".join(findings)

    if user_input == "recommendations":

        recs = get_recommendations()

        if not recs:

            return "No recommendations"

        return "\n".join(recs)

    if user_input.startswith(
        "add repo "
    ):

        url = user_input.replace(
            "add repo ",
            ""
        ).strip()

        return add_repo(url)

    return None
