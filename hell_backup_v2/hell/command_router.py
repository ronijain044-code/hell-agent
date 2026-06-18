from knowledge_manager import (
    list_repos,
    update_all
)

from repo_manager import (
    add_repo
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

    if user_input.startswith(
        "add repo "
    ):

        url = user_input.replace(
            "add repo ",
            ""
        ).strip()

        return add_repo(url)

    return None
