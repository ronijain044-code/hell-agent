import subprocess
import time


def run_command(command):

    start_time = time.time()

    try:

        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True
        )

        end_time = time.time()

        return {

            "success": result.returncode == 0,

            "command": command,

            "stdout": result.stdout,

            "stderr": result.stderr,

            "returncode": result.returncode,

            "runtime": round(
                end_time - start_time,
                2
            )
        }

    except Exception as e:

        return {

            "success": False,

            "command": command,

            "stdout": "",

            "stderr": str(e),

            "returncode": -1,

            "runtime": 0
        }
