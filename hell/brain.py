import ollama
import json
import re
import os
import subprocess
from datetime import datetime

from toolfinder import extract_tools
from executor_v2 import run_command
from workflow_runner import run_workflow
from memory_engine import add_history, add_finding, get_history, semantic_search
from tool_profiles import TOOLS
from report_generator import generate_report
from installer import auto_install, check_installed


# ─── Helpers ──────────────────────────────────────────────────────────────────

def strip_scheme(target):
    return re.sub(r'^https?://', '', target or '').rstrip('/').split('/')[0]


def get_url(target):
    if not target:
        return None
    if target.startswith('http'):
        return target
    return f'http://{target}'


def is_web(target):
    if not target:
        return False
    return target.startswith('http') or (
        '.' in target and not re.match(r'^\d+\.\d+\.\d+\.\d+$', target)
    )


def extract_target(task):
    url = re.search(r'https?://[^\s]+', task)
    if url:
        return url.group(0)
    ip = re.search(r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})', task)
    if ip:
        return ip.group(1)
    domain = re.search(
        r'\b([a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?'
        r'\.([a-zA-Z]{2,}))\b', task
    )
    if domain:
        return domain.group(0)
    return None


def find_wordlist():
    candidates = [
        '/usr/share/wordlists/dirb/common.txt',
        '/usr/share/wordlists/dirbuster/directory-list-2.3-small.txt',
        '/usr/share/seclists/Discovery/Web-Content/common.txt',
        '/usr/share/dirb/wordlists/common.txt',
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return None


# ─── Smart Command Builder ─────────────────────────────────────────────────────

def smart_commands(task):
    target = extract_target(task)
    task_lower = task.lower()
    commands = []
    tools_needed = []

    if not target:
        return [], []

    web = is_web(target)
    url = get_url(target) if web else None
    host = strip_scheme(target) if target else None
    wordlist = find_wordlist()

    # ── Subdomain Enumeration ──
    if any(w in task_lower for w in ['subdomain', 'sub', 'dns']):
        domain = host if host else target
        commands += [
            f"subfinder -d {domain} -silent",
            f"assetfinder --subs-only {domain}",
        ]
        tools_needed += ['subfinder', 'assetfinder']
        return commands, tools_needed

    # ── Web Recon ──
    if web or any(w in task_lower for w in ['web', 'http', 'site', 'url']):
        commands += [
            f"whatweb {url} -a 3",
            f"katana -u {url} -silent -jc -d 3",
            f"wafw00f {url}",
        ]
        tools_needed += ['whatweb', 'katana', 'wafw00f']

        if wordlist:
            commands.append(
                f"gobuster dir -u {url} -w {wordlist} -q 2>/dev/null"
            )
            tools_needed.append('gobuster')

        if any(w in task_lower for w in ['vuln', 'nuclei', 'vulnerability']):
            commands.append(f"nuclei -u {url} -severity medium,high,critical -silent")
            tools_needed.append('nuclei')

        if any(w in task_lower for w in ['sql', 'inject']):
            commands.append(f"sqlmap -u {url} --batch --level=2 --risk=1")
            tools_needed.append('sqlmap')

        return commands, tools_needed

    # ── SMB Enum ──
    if any(w in task_lower for w in ['smb', 'samba', 'shares', 'netbios']):
        commands += [
            f"nmap -sV -Pn -T4 -p 445,139 {host}",
            f"netexec smb {host}",
            f"enum4linux -a {host}",
            f"smbclient -L //{host} -N -t 10",
        ]
        tools_needed += ['nmap', 'netexec', 'enum4linux', 'smbclient']
        return commands, tools_needed

    # ── Active Directory ──
    if any(w in task_lower for w in ['ldap', 'active directory', 'ad', 'domain controller', 'kerberos']):
        commands += [
            f"nmap -sV -Pn -T4 -p 389,636,88,445 {host}",
            f"netexec ldap {host}",
            f"ldapsearch -x -H ldap://{host} -b ''",
        ]
        tools_needed += ['nmap', 'netexec', 'ldapsearch']
        return commands, tools_needed

    # ── SSH ──
    if any(w in task_lower for w in ['ssh']):
        commands += [
            f"nmap -sV -Pn -p 22 {host}",
            f"ssh-audit {host}",
        ]
        tools_needed += ['nmap', 'ssh-audit']
        return commands, tools_needed

    # ── Full Scan ──
    if any(w in task_lower for w in ['full', 'all', 'complete', 'everything']):
        commands += [
            f"nmap -sV -Pn -T4 {host}",
            f"nmap -sV -Pn -p- --min-rate 5000 {host}",
            f"nmap -sV -Pn --script vuln -T4 {host}",
            f"nmap -O -Pn {host}",
        ]
        tools_needed += ['nmap']
        return commands, tools_needed

    # ── Default Recon ──
    commands += [f"nmap -sV -Pn -T4 {host}"]
    tools_needed += ['nmap']
    return commands, tools_needed


# ─── GitHub Integration ────────────────────────────────────────────────────────

class GitHubManager:
    def __init__(self, repo_path=None):
        self.repo_path = repo_path or os.path.expanduser("~/hell-agent")
        self.enabled = self._check_git()

    def _check_git(self):
        try:
            result = subprocess.run(
                "git -C " + self.repo_path + " status",
                shell=True, capture_output=True, text=True
            )
            return result.returncode == 0
        except Exception:
            return False

    def save_report(self, task, report_content):
        """Save report to file and optionally push to GitHub."""
        if not self.enabled:
            return None

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_task = re.sub(r'[^a-zA-Z0-9_-]', '_', task[:40])
        reports_dir = os.path.join(self.repo_path, "reports")
        os.makedirs(reports_dir, exist_ok=True)

        filename = os.path.join(reports_dir, f"{timestamp}_{safe_task}.md")

        with open(filename, 'w') as f:
            f.write(f"# Hell Agent Report\n\n")
            f.write(f"**Task:** {task}\n")
            f.write(f"**Time:** {datetime.now()}\n\n")
            f.write(f"```\n{report_content}\n```\n")

        print(f"\n[GITHUB] Report saved: {filename}")

        answer = input("[GITHUB] Push to GitHub? [Y/n]: ").strip().lower()
        if answer != 'n':
            self._push(filename, task)
        return filename

    def _push(self, filepath, task):
        try:
            cmds = [
                f"git -C {self.repo_path} add {filepath}",
                f'git -C {self.repo_path} commit -m "Hell report: {task[:50]}"',
                f"git -C {self.repo_path} push"
            ]
            for cmd in cmds:
                result = subprocess.run(
                    cmd, shell=True, capture_output=True, text=True
                )
                if result.returncode != 0:
                    print(f"[GITHUB] Warning: {result.stderr[:200]}")
                else:
                    print(f"[GITHUB] ✅ {cmd.split('git -C')[1][:40]}")
        except Exception as e:
            print(f"[GITHUB] Error: {e}")


# ─── Hell Brain ────────────────────────────────────────────────────────────────

class HellBrain:
    def __init__(self, model="llama3.2"):
        self.model = model
        self.session_memory = get_history()
        self.github = GitHubManager()
        self._test_llm()

    def _test_llm(self):
        try:
            ollama.chat(
                model=self.model,
                messages=[{"role": "user", "content": "ok"}],
                options={"num_ctx": 64, "num_predict": 5}
            )
            print(f"[BRAIN] LLM online: {self.model}")
        except Exception as e:
            print(f"[BRAIN] LLM error: {e}")
            self.model = None

    def llm(self, prompt, max_tokens=800):
        if not self.model:
            return None
        try:
            r = ollama.chat(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are Hell, an elite autonomous penetration tester. "
                            "You know every tool, every flag, every technique. "
                            "You think like a senior red teamer. "
                            "When asked for JSON, return only valid JSON. "
                            "Never use placeholder values like <url> or TARGET. "
                            "Always use the actual target value provided."
                        )
                    },
                    {"role": "user", "content": prompt}
                ],
                options={"temperature": 0.2, "num_ctx": 4096, "num_predict": max_tokens}
            )
            return r["message"]["content"].strip()
        except Exception:
            return None

    def llm_json(self, prompt, max_tokens=600):
        resp = self.llm(prompt, max_tokens)
        if not resp:
            return {}
        try:
            # Extract JSON from response even if LLM adds extra text
            match = re.search(r'\{.*\}', resp, re.DOTALL)
            if match:
                return json.loads(match.group(0))
        except Exception:
            pass
        return {}

    def enhance_commands(self, task, base_commands, target):
        """LLM checks if base commands are optimal and adds improvements."""
        if not self.model or not base_commands:
            return base_commands

        prompt = f"""Task: {task}
Target: {target}
Current commands planned:
{json.dumps(base_commands, indent=2)}

Are these commands correct and complete?
If any command has wrong flags or syntax, fix it.
Only add commands if truly needed.
Actual target is: {target}

Reply in JSON:
{{
  "commands": ["corrected or same command 1", "command 2"],
  "reason": "brief explanation"
}}"""

        data = self.llm_json(prompt, max_tokens=500)
        corrected = data.get("commands", [])

        # Safety check — reject any command with angle brackets (placeholders)
        valid = [c for c in corrected if '<' not in c and '>' not in c
                 and 'TARGET' not in c and c.strip()]

        if len(valid) >= len(base_commands):
            return valid
        return base_commands

    def fix_command(self, failed_cmd, error, task, target):
        """LLM generates a corrected version of a failed command."""
        if not self.model:
            return None

        prompt = f"""Task: {task}
Target: {target}
Failed command: {failed_cmd}
Error: {error[:400]}

The actual target value is: {target}
Generate a corrected command that will work.
Common fixes:
- httpx uses positional URL: httpx URL (no -u flag)
- gobuster needs -u and -w flags both
- nmap cannot use http:// prefix, use bare IP/hostname
- smbclient timeout: add -t 10

Reply in JSON:
{{
  "fixed_command": "complete corrected command here",
  "explanation": "what was wrong"
}}"""

        data = self.llm_json(prompt, max_tokens=300)
        fixed = data.get("fixed_command", "")

        # Reject if still has placeholders
        if not fixed or '<' in fixed or '>' in fixed or 'TARGET' in fixed:
            return None
        return fixed

    def analyze_results(self, task, results, target):
        """LLM analyzes tool outputs and gives real intelligence."""
        if not self.model:
            return None

        outputs = []
        for r in results:
            if r.get("stdout") and r.get("success"):
                cmd = r.get("command", "")
                out = r["stdout"][:600]
                outputs.append(f"[{cmd}]\n{out}")

        if not outputs:
            return None

        prompt = f"""You are Hell, elite pentester analyzing scan results.

Task: {task}
Target: {target}

Scan outputs:
{chr(10).join(outputs[:4])}

Provide a tactical analysis:
1. What services/technologies were found
2. Specific vulnerabilities or weaknesses observed
3. Exact next commands to run (with real flags and target)
4. Priority assessment

Be specific and actionable. Use exact tool commands."""

        return self.llm(prompt, max_tokens=600)

    def run_task(self, task):
        print(f"\n{'='*60}")
        print(f"🔥  {task}")
        print(f"{'='*60}\n")

        target = extract_target(task)

        # Step 1 — Build commands
        commands, tools_needed = smart_commands(task)

        if not commands:
            print("[!] No target detected. Include an IP, domain, or URL.")
            return

        # Step 2 — Auto install missing tools
        for tool in tools_needed:
            if not check_installed(tool):
                auto_install(tool)

        # Step 3 — LLM enhancement
        commands = self.enhance_commands(task, commands, target)

        print(f"[PLAN] {len(commands)} commands:")
        for i, c in enumerate(commands, 1):
            print(f"  {i}. {c}")
        print()

        # Step 4 — Execute
        result = run_workflow(commands)

        # Step 5 — Recovery loop
        recovery = []
        for res in result.get("results", []):
            if not res.get("success"):
                stderr = res.get("stderr", "")
                print(f"\n[RECOVERY] Failed: {res['command'][:60]}")
                print(f"[RECOVERY] Error: {stderr[:120]}")

                fixed = self.fix_command(
                    res["command"], stderr, task, target or ""
                )

                if fixed:
                    print(f"[RECOVERY] Retry: {fixed}")
                    retry = run_command(fixed)
                    recovery.append(retry)
                    status = "✅ Success" if retry.get("success") else "❌ Failed again"
                    print(f"[RECOVERY] {status}")
                else:
                    print("[RECOVERY] No fix found, skipping.")

        # Merge recovery results
        if recovery:
            result["results"].extend(recovery)
            result["executed"] = len(result["results"])
            result["success"] = sum(
                1 for r in result["results"] if r.get("success")
            )
            result["failed"] = result["executed"] - result["success"]

        # Step 6 — Save findings to memory
        for res in result.get("results", []):
            if res.get("success") and res.get("stdout"):
                add_finding(res["stdout"])

        # Step 7 — Report
        report = generate_report(task, result)
        print(report)

        # Step 8 — LLM intelligence analysis
        analysis = self.analyze_results(task, result.get("results", []), target)
        if analysis:
            print(f"\n{'='*60}")
            print("🧠  HELL INTELLIGENCE")
            print(f"{'='*60}")
            print(analysis)

        # Step 9 — GitHub (save + ask to push)
        full_output = report
        if analysis:
            full_output += f"\n\n## Intelligence Analysis\n{analysis}"
        self.github.save_report(task, full_output)

        # Step 10 — Update session memory
        add_history(task)
        self.session_memory = get_history()

        return report


# ─── Entry Point ──────────────────────────────────────────────────────────────

HELP_TEXT = """
╔══════════════════════════════════════════════════════════╗
║           HELL AGENT — GOD MODE v6                      ║
║   LLM Brain + Auto-Install + Recovery + GitHub          ║
╚══════════════════════════════════════════════════════════╝

Example tasks:
  web recon on https://webscraper.io
  subdomain enum on google.com
  smb enum on 192.168.1.10
  full scan on 10.10.10.5
  vuln scan on https://testphp.vulnweb.com
  ssh audit on 192.168.1.1

Commands:
  history          — show past tasks
  findings         — show saved findings
  exit / quit      — exit Hell
"""


if __name__ == "__main__":
    print(HELP_TEXT)
    brain = HellBrain()

    while True:
        try:
            task = input("\nHell > ").strip()
            if not task:
                continue

            if task.lower() == "history":
                h = get_history()
                for item in h[-10:]:
                    print(f"  {item.get('timestamp','')} | {item.get('task','')}")
                continue

            if task.lower() == "findings":
                from memory_engine import get_findings
                for f in get_findings()[-5:]:
                    print(f"  {f[:200]}")
                continue

            if task.lower() in ["exit", "quit", "bye"]:
                print("Hell shutting down.")
                break

            brain.run_task(task)

        except KeyboardInterrupt:
            print("\n[Interrupted]")
            break
        except Exception as e:
            print(f"[ERROR] {e}")
            import traceback
            traceback.print_exc()
