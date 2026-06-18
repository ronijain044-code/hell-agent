import subprocess
import time


def run_command(command, timeout=120):

    start_time = time.time()

    try:

        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout
        )

        end_time = time.time()

        return {
            "success": result.returncode == 0,
            "command": command,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode,
            "runtime": round(end_time - start_time, 2)
        }

    except subprocess.TimeoutExpired:

        return {
            "success": False,
            "command": command,
            "stdout": "",
            "stderr": f"Command timed out after {timeout}s",
            "returncode": -1,
            "runtime": timeout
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
