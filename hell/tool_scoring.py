import json
import os

DB = "/mnt/c/AI/Memory/tool_scores.json"


def load_scores():

    if not os.path.exists(DB):

        return {}

    try:

        with open(DB, "r") as f:

            return json.load(f)

    except Exception:

        return {}


def save_scores(data):

    with open(DB, "w") as f:

        json.dump(
            data,
            f,
            indent=4
        )


def register_success(tool):

    data = load_scores()

    if tool not in data:

        data[tool] = {
            "success": 0,
            "failure": 0
        }

    data[tool]["success"] += 1

    save_scores(data)


def register_failure(tool):

    data = load_scores()

    if tool not in data:

        data[tool] = {
            "success": 0,
            "failure": 0
        }

    data[tool]["failure"] += 1

    save_scores(data)


def score(tool):

    data = load_scores()

    if tool not in data:

        return 50

    success = data[tool]["success"]

    failure = data[tool]["failure"]

    total = success + failure

    if total == 0:

        return 50

    return int(
        (success / total) * 100
    )
