import json
import os

DB = "/mnt/c/AI/Memory/knowledge_graph.json"


def load_graph():

    if not os.path.exists(DB):

        return {
            "observations": [],
            "recommendations": [],
            "tasks": []
        }

    try:

        with open(DB, "r") as f:

            return json.load(f)

    except Exception:

        return {
            "observations": [],
            "recommendations": [],
            "tasks": []
        }


def save_graph(graph):

    with open(DB, "w") as f:

        json.dump(
            graph,
            f,
            indent=4
        )


def add_task(task):

    graph = load_graph()

    graph["tasks"].append(task)

    save_graph(graph)


def add_observation(item):

    graph = load_graph()

    graph["observations"].append(item)

    save_graph(graph)


def add_recommendation(item):

    graph = load_graph()

    graph["recommendations"].append(item)

    save_graph(graph)
