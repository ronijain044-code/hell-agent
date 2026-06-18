import json
import os


MEMORY_FILE = "/mnt/c/AI/Memory/memory.json"


def default_memory():

    return {
        "history": [],
        "findings": [],
        "recommendations": []
    }


def load_memory():

    if not os.path.exists(MEMORY_FILE):

        memory = default_memory()

        save_memory(memory)

        return memory

    try:

        with open(
            MEMORY_FILE,
            "r",
            encoding="utf-8"
        ) as f:

            content = f.read().strip()

            if not content:

                memory = default_memory()

                save_memory(memory)

                return memory

            return json.loads(content)

    except Exception:

        memory = default_memory()

        save_memory(memory)

        return memory


def save_memory(memory):

    with open(
        MEMORY_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            memory,
            f,
            indent=2
        )


def add_history(task):

    memory = load_memory()

    memory["history"].append(task)

    save_memory(memory)


def get_history():

    return load_memory()["history"]


def add_finding(finding):

    memory = load_memory()

    if finding not in memory["findings"]:

        memory["findings"].append(
            finding
        )

    save_memory(memory)


def get_findings():

    return load_memory()["findings"]


def add_recommendation(item):

    memory = load_memory()

    if item not in memory["recommendations"]:

        memory["recommendations"].append(
            item
        )

    save_memory(memory)


def get_recommendations():

    return load_memory()["recommendations"]
