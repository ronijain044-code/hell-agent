import subprocess

def search_knowledge(query):

    try:
        result = subprocess.run(
            [
                "python3",
                "/mnt/c/AI/Knowledge/scripts/ask_sec.py",
                query
            ],
            capture_output=True,
            text=True
        )

        return result.stdout

    except Exception as e:
        return f"Knowledge error: {e}"
