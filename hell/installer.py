import subprocess


def check_installed(tool):
    try:
        result = subprocess.run(
            f"which {tool}",
            shell=True,
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0 and result.stdout.strip() != ""
    except Exception:
        return False


def auto_install(tool):
    if check_installed(tool):
        return True

    print(f"\n[AUTO-INSTALL] {tool} not found. Installing now...")

    try:
        from tool_profiles import TOOLS
        profile = TOOLS.get(tool, {})
        install_cmds = profile.get("install", [])

        if not install_cmds:
            print(f"[AUTO-INSTALL] No recipe for {tool}. Trying apt...")
            install_cmds = [f"sudo apt install -y {tool}"]

        for cmd in install_cmds:
            print(f"  Running: {cmd}")
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=300
            )
            if result.returncode == 0:
                print(f"  [OK] Step done")
            else:
                print(f"  [WARN] {result.stderr[:150]}")

        if check_installed(tool):
            print(f"[AUTO-INSTALL] ✅ {tool} installed successfully")
            return True
        else:
            print(f"[AUTO-INSTALL] ❌ {tool} still not available after install")
            return False

    except Exception as e:
        print(f"[AUTO-INSTALL] Error: {e}")
        return False
