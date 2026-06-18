import os
import subprocess

REPO_DIR = "/mnt/c/AI/Knowledge/repos"


def add_repo(url):

    os.makedirs(
        REPO_DIR,
        exist_ok=True
    )

    repo_name = (
        url.rstrip("/")
        .split("/")[-1]
    )

    target = os.path.join(
        REPO_DIR,
        repo_name
    )

    if os.path.exists(target):

        return f"[EXISTS] {repo_name}"

    try:

        subprocess.run(
            [
                "git",
                "clone",
                url,
                target
            ],
            check=True
        )

        subprocess.run(
            [
                "python3",
                os.path.expanduser(
                    "~/hell-agent/hell/repo_indexer.py"
                )
            ],
            check=True
        )

        return (
            f"[CLONED] {repo_name}\n"
            f"[INDEX UPDATED]"
        )

    except Exception as e:

        return f"[ERROR] {e}"
