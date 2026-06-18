import json
import os
from datetime import datetime


RESULT_DIR = "/mnt/c/AI/Memory/results"


def save_results(task, data):

    os.makedirs(
        RESULT_DIR,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    filename = os.path.join(
        RESULT_DIR,
        f"{timestamp}.json"
    )

    payload = {

        "task": task,

        "timestamp": timestamp,

        "data": data
    }

    with open(
        filename,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            payload,
            f,
            indent=2
        )

    return filename
