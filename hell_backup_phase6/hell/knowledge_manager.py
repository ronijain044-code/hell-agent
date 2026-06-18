import os
import subprocess

REPO_DIR = "/mnt/c/AI/Knowledge/repos"


def list_repos():

    if not os.path.exists(REPO_DIR):
        return []

    return sorted(
        [
            d
            for d in os.listdir(REPO_DIR)
            if os.path.isdir(
                os.path.join(REPO_DIR, d)
            )
        ]
    )


def update_repo(repo_name):

    path = os.path.join(
        REPO_DIR,
        repo_name
    )

    if not os.path.exists(path):

        return f"[NOT FOUND] {repo_name}"

    try:

        subprocess.run(
            [
                "git",
                "-C",
                path,
                "pull"
            ],
            check=True,
            capture_output=True,
            text=True
        )

        return f"[UPDATED] {repo_name}"

    except Exception as e:

        return f"[ERROR] {repo_name}: {e}"


def rebuild_index():

    try:

        subprocess.run(
            [
                "python3",
                os.path.expanduser(
                    "~/hell-agent/hell/repo_indexer.py"
                )
            ],
            check=True
        )

        return "[INDEX REBUILT]"

    except Exception as e:

        return f"[INDEX ERROR] {e}"


def update_all():

    results = []

    for repo in list_repos():

        results.append(
            update_repo(repo)
        )

    results.append(
        rebuild_index()
    )

    return results
