import subprocess
import time

# Per-tool timeout overrides (seconds)
TOOL_TIMEOUTS = {
    "subfinder": 300,
    "amass": 600,
    "katana": 180,
    "nuclei": 300,
    "nmap": 180,
    "gobuster": 180,
    "ffuf": 180,
}


def get_timeout(command, default=120):
    tool = command.strip().split()[0] if command.strip() else ""
    return TOOL_TIMEOUTS.get(tool, default)


def run_command(command, timeout=None):
    if timeout is None:
        timeout = get_timeout(command)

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
