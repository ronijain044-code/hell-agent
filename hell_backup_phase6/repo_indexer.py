import os
import json

REPO_DIR = "/mnt/c/AI/Knowledge/repos"

OUTPUT_DB = "/mnt/c/AI/Knowledge/repo_index.json"


def build_index():

    data = []

    for root, dirs, files in os.walk(REPO_DIR):

        for file in files:

            if not file.endswith(".md"):
                continue

            path = os.path.join(root, file)

            try:

                with open(
                    path,
                    "r",
                    encoding="utf-8",
                    errors="ignore"
                ) as f:

                    content = f.read()

                repo_name = path.split("/repos/")[1].split("/")[0]

                data.append({

                    "repo": repo_name,

                    "file": file,

                    "path": path,

                    "content": content[:50000]
                })

            except Exception as e:

                print(
                    f"[ERROR] {path}: {e}"
                )

    with open(
        OUTPUT_DB,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            indent=2
        )

    print(
        f"[+] Indexed {len(data)} markdown files"
    )


if __name__ == "__main__":

    build_index()
