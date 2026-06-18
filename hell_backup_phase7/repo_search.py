import json

DB = "/mnt/c/AI/Knowledge/repo_index.json"


def search_repo(query):

    query = query.lower()

    with open(
        DB,
        "r",
        encoding="utf-8"
    ) as f:

        data = json.load(f)

    results = []

    for item in data:

        score = item["content"].lower().count(query)

        if score > 0:

            results.append(
                (
                    score,
                    item
                )
            )

    results.sort(
        key=lambda x: x[0],
        reverse=True
    )

    return results[:10]
