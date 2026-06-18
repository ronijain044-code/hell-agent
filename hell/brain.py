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
    return target if target.startswith('http') else f'http://{target}'


def is_web(target):
    if not target:
        return False
    return target.startswith('http') or (
        '.' in target and not re.match(r'^\d+\.\d+\.\d+\.\d+$', target)
        and not target.endswith('.com') is False
    )


def is_ip(target):
    return bool(re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$', target or ''))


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


def clean_output(text, max_chars=800):
    """Trim and clean tool output for LLM analysis."""
    lines = text.splitlines()
    # Remove empty lines and known noise
    lines = [l for l in lines if l.strip() and
             'INF' not in l[:5] and 'WRN' not in l[:5]]
    return '\n'.join(lines)[:max_chars]


# ─── Smart Command Builder ─────────────────────────────────────────────────────

def smart_commands(task):
    target = extract_target(task)
    task_lower = task.lower()
    commands = []
    tools_needed = []

    if not target:
        return [], []

    host = strip_scheme(target)
    url = get_url(target)
    wordlist = find_wordlist()
    ip_target = is_ip(target)

    # ── Subdomain Enumeration ──
    if any(w in task_lower for w in ['subdomain', 'sub domain', 'dns enum', 'subdomains']):
        domain = host
        commands = [
            f"subfinder -d {domain} -silent -timeout 30",
            f"assetfinder --subs-only {domain}",
        ]
        tools_needed = ['subfinder', 'assetfinder']
        return commands, tools_needed

    # ── Web Recon ──
    if not ip_target and any(w in task_lower for w in [
        'web', 'http', 'site', 'url', 'recon', 'scan'
    ]) or (target and target.startswith('http')):
        commands = [
            f"whatweb {url} -a 3",
            f"katana -u {url} -silent -jc -d 3",
            f"wafw00f {url}",
        ]
        tools_needed = ['whatweb', 'katana', 'wafw00f']

        if wordlist:
            commands.append(
                f"gobuster dir -u {url} -w {wordlist} -q 2>/dev/null"
            )
            tools_needed.append('gobuster')

        if any(w in task_lower for w in ['vuln', 'nuclei', 'vulnerability']):
            commands.append(f"nuclei -u {url} -severity medium,high,critical -silent")
            tools_needed.append('nuclei')

        if any(w in task_lower for w in ['sql', 'inject']):
            commands.append(f"sqlmap -u {url} --batch --level=1 --risk=1")
            tools_needed.append('sqlmap')

        return commands, tools_needed

    # ── SMB Enum ──
    if any(w in task_lower for w in ['smb', 'samba', 'shares', 'netbios']):
        commands = [
            f"nmap -sV -Pn -T4 -p 445,139 {host}",
            f"netexec smb {host}",
            f"enum4linux -a {host}",
            f"smbclient -L //{host} -N -t 10",
        ]
        tools_needed = ['nmap', 'netexec', 'enum4linux', 'smbclient']
        return commands, tools_needed

    # ── Active Directory / LDAP ──
    if any(w in task_lower for w in [
        'ldap', 'active directory', ' ad ', 'domain controller', 'kerberos'
    ]):
        commands = [
            f"nmap -sV -Pn -T4 -p 389,636,88,445 {host}",
            f"netexec ldap {host}",
            f"ldapsearch -x -H ldap://{host} -b ''",
        ]
        tools_needed = ['nmap', 'netexec', 'ldapsearch']
        return commands, tools_needed

    # ── SSH ──
    if 'ssh' in task_lower:
        commands = [
            f"nmap -sV -Pn -p 22 {host}",
            f"ssh-audit {host}",
        ]
        tools_needed = ['nmap', 'ssh-audit']
        return commands, tools_needed

    # ── Full Scan ──
    if any(w in task_lower for w in ['full', 'all ports', 'complete', 'everything']):
        commands = [
            f"nmap -sV -Pn -T4 {host}",
            f"nmap -sV -Pn -p- --min-rate 5000 {host}",
            f"nmap -sV -Pn --script vuln -T4 {host}",
            f"nmap -O -Pn {host}",
        ]
        tools_needed = ['nmap']
        return commands, tools_needed

    # ── Vuln Scan ──
    if any(w in task_lower for w in ['vuln', 'vulnerability', 'nuclei']):
        if target.startswith('http'):
            commands = [f"nuclei -u {url} -severity medium,high,critical -silent"]
        else:
            commands = [f"nmap -sV -Pn --script vuln -T4 {host}"]
        tools_needed = ['nuclei', 'nmap']
        return commands, tools_needed

    # ── Default: basic recon ──
    commands = [f"nmap -sV -Pn -T4 {host}"]
    tools_needed = ['nmap']
    return commands, tools_needed


# ─── GitHub Integration ────────────────────────────────────────────────────────

class GitHubManager:
    def __init__(self):
        self.repo_path = os.path.expanduser("~/hell-agent")
        self.reports_dir = os.path.join(self.repo_path, "reports")
        os.makedirs(self.reports_dir, exist_ok=True)
        self.git_ok = self._check_git()
        self.remote_ok = self._check_remote()

    def _run(self, cmd):
        try:
            r = subprocess.run(
                cmd, shell=True, capture_output=True,
                text=True, cwd=self.repo_path
            )
            return r.returncode == 0, r.stdout.strip(), r.stderr.strip()
        except Exception as e:
            return False, "", str(e)

    def _check_git(self):
        ok, _, _ = self._run("git status")
        return ok

    def _check_remote(self):
        ok, out, _ = self._run("git remote -v")
        return ok and "origin" in out

    def save_and_push(self, task, report, analysis=None):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe = re.sub(r'[^a-zA-Z0-9_-]', '_', task[:50])
        filepath = os.path.join(self.reports_dir, f"{timestamp}_{safe}.md")

        content = f"# Hell Agent Report\n\n"
        content += f"**Task:** {task}\n"
        content += f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        content += f"## Execution Report\n```\n{report}\n```\n"
        if analysis:
            content += f"\n## Intelligence Analysis\n{analysis}\n"

        with open(filepath, 'w') as f:
            f.write(content)

        print(f"\n[GITHUB] Report saved → {filepath}")

        if not self.git_ok:
            print("[GITHUB] Git not initialized. Skipping push.")
            return filepath

        if not self.remote_ok:
            print("[GITHUB] No remote configured.")
            print("[GITHUB] Run: git remote add origin https://github.com/ronijain044-code/hell-agent.git")
            return filepath

        answer = input("[GITHUB] Push to GitHub? [Y/n]: ").strip().lower()
        if answer == 'n':
            print("[GITHUB] Skipped.")
            return filepath

        ok, _, err = self._run(f"git add {filepath}")
        ok2, _, err2 = self._run(f'git commit -m "Hell report: {task[:60]}"')
        ok3, out3, err3 = self._run("git push")

        if ok3:
            print("[GITHUB] ✅ Pushed to GitHub")
            ok4, url, _ = self._run("gh repo view --json url -q .url 2>/dev/null")
            if ok4 and url:
                print(f"[GITHUB] → {url}/blob/main/reports/{os.path.basename(filepath)}")
        else:
            print(f"[GITHUB] ❌ Push failed: {err3[:200]}")

        return filepath


# ─── LLM Brain ────────────────────────────────────────────────────────────────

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
                options={"num_ctx": 64, "num_predict": 3}
            )
            print(f"[BRAIN] LLM online: {self.model}")
        except Exception as e:
            print(f"[BRAIN] LLM offline: {e}")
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
                            "You are Hell, an elite senior penetration tester with 15 years experience. "
                            "You know every security tool, every flag, every CVE, every technique. "
                            "CRITICAL RULE: Only analyze information that was ACTUALLY in the tool outputs provided. "
                            "Never invent or assume services that weren't shown in the output. "
                            "Be specific, tactical, and accurate. "
                            "When you suggest commands, use real flags and the actual target value given."
                        )
                    },
                    {"role": "user", "content": prompt}
                ],
                options={
                    "temperature": 0.2,
                    "num_ctx": 4096,
                    "num_predict": max_tokens
                }
            )
            return r["message"]["content"].strip()
        except Exception as e:
            return None

    def llm_json(self, prompt, max_tokens=500):
        resp = self.llm(prompt, max_tokens)
        if not resp:
            return {}
        try:
            match = re.search(r'\{.*\}', resp, re.DOTALL)
            if match:
                return json.loads(match.group(0))
        except Exception:
            pass
        return {}

    def fix_command(self, failed_cmd, error, task, target):
        """LLM generates a corrected version of a failed command."""
        if not self.model:
            return None

        # Known fixes we can apply without LLM
        known_fixes = {
            "httpx": lambda t: f"httpx {t}",
            "gobuster": lambda t: (
                f"gobuster dir -u {t} -w /usr/share/wordlists/dirb/common.txt -q"
                if find_wordlist() else None
            ),
            "subfinder": lambda t: f"subfinder -d {strip_scheme(t)} -silent -timeout 30",
            "masscan": lambda t: f"nmap -sV -Pn -T4 {strip_scheme(t)}",
        }

        tool = failed_cmd.strip().split()[0]
        if tool in known_fixes:
            fix = known_fixes[tool](target or "")
            if fix:
                return fix

        prompt = f"""Task: {task}
Actual target: {target}
Failed command: {failed_cmd}
Error: {error[:300]}

Write a corrected command. Use the actual target value: {target}
Rules:
- httpx syntax: httpx URL (no -u flag, URL is positional)
- gobuster syntax: gobuster dir -u URL -w WORDLIST
- nmap cannot accept http:// prefix, use bare IP or hostname
- No placeholder values like <url> or TARGET

Reply JSON only:
{{"fixed_command": "the corrected command"}}"""

        data = self.llm_json(prompt, 200)
        fixed = data.get("fixed_command", "")
        if not fixed or '<' in fixed or '>' in fixed or 'TARGET' in fixed:
            return None
        return fixed

    def analyze_results(self, task, results, target):
        """LLM analyzes only actual tool output — no hallucination."""
        if not self.model:
            return None

        outputs = []
        for r in results:
            if r.get("success") and r.get("stdout"):
                out = clean_output(r["stdout"], 600)
                if out.strip():
                    cmd = r.get("command", "unknown")
                    outputs.append(f"[Tool: {cmd}]\n{out}")

        if not outputs:
            return "No successful output to analyze."

        prompt = f"""Task: {task}
Target: {target}

ACTUAL tool outputs (analyze ONLY what is shown here):
---
{chr(10).join(outputs[:4])}
---

Based ONLY on the actual output above:
1. What was actually found? (ports, services, subdomains, technologies)
2. What specific weaknesses or interesting findings stand out?
3. What are the exact next commands to run based on these findings?
   (provide real commands with the actual target {target})
4. Risk priority of findings

Do NOT mention anything not visible in the output above."""

        return self.llm(prompt, 700)

    def run_task(self, task):
        print(f"\n{'='*60}")
        print(f"🔥  {task}")
        print(f"{'='*60}\n")

        target = extract_target(task)

        # Step 1 — Build smart commands
        commands, tools_needed = smart_commands(task)

        if not commands:
            print("[!] No target found. Include an IP, domain, or URL.")
            print("    Examples:")
            print("      web recon on https://example.com")
            print("      smb enum on 192.168.1.10")
            print("      subdomain enum on example.com")
            return

        # Step 2 — Auto-install missing tools
        for tool in tools_needed:
            if not check_installed(tool):
                auto_install(tool)

        print(f"[PLAN] {len(commands)} commands:")
        for i, c in enumerate(commands, 1):
            print(f"  {i}. {c}")
        print()

        # Step 3 — Execute
        result = run_workflow(commands)

        # Step 4 — Recovery for failures
        recovery = []
        for res in result.get("results", []):
            if not res.get("success"):
                stderr = res.get("stderr", "")
                if "timed out" in stderr:
                    print(f"[RECOVERY] Timeout on: {res['command'][:50]} — skipping")
                    continue

                print(f"\n[RECOVERY] Failed: {res['command'][:60]}")
                print(f"[RECOVERY] Error:  {stderr[:100]}")

                fixed = self.fix_command(
                    res["command"], stderr, task, target or ""
                )
                if fixed:
                    print(f"[RECOVERY] Retry:  {fixed}")
                    retry = run_command(fixed)
                    recovery.append(retry)
                    print(f"[RECOVERY] {'✅ Success' if retry.get('success') else '❌ Failed again'}")
                else:
                    print("[RECOVERY] No fix found.")

        if recovery:
            result["results"].extend(recovery)
            result["executed"] = len(result["results"])
            result["success"] = sum(1 for r in result["results"] if r.get("success"))
            result["failed"] = result["executed"] - result["success"]

        # Step 5 — Save findings
        for res in result.get("results", []):
            if res.get("success") and res.get("stdout"):
                add_finding(res["stdout"])

        # Step 6 — Report
        report = generate_report(task, result)
        print(report)

        # Step 7 — Intelligence analysis (only real output)
        analysis = self.analyze_results(task, result.get("results", []), target)
        if analysis:
            print(f"\n{'='*60}")
            print("🧠  HELL INTELLIGENCE")
            print(f"{'='*60}")
            print(analysis)

        # Step 8 — Save and GitHub push
        self.github.save_and_push(task, report, analysis)

        # Step 9 — Update memory
        add_history(task)
        self.session_memory = get_history()

        return report


# ─── Entry Point ──────────────────────────────────────────────────────────────

BANNER = """
╔══════════════════════════════════════════════════════════════╗
║              HELL AGENT — GOD MODE v7                       ║
║     LLM Brain · Auto-Install · Recovery · GitHub            ║
╚══════════════════════════════════════════════════════════════╝

Tasks:
  web recon on https://webscraper.io
  subdomain enum on google.com
  smb enum on 192.168.1.10
  full scan on 10.10.10.5
  vuln scan on https://testphp.vulnweb.com
  ssh audit on 192.168.1.1

Commands:
  history    — show past tasks
  findings   — show saved findings
  exit       — quit
"""


if __name__ == "__main__":
    print(BANNER)
    brain = HellBrain()

    while True:
        try:
            task = input("\nHell > ").strip()
            if not task:
                continue

            if task.lower() == "history":
                h = get_history()[-10:]
                if not h:
                    print("  No history yet.")
                for item in h:
                    ts = item.get('timestamp', '')[:19]
                    t = item.get('task', '')
                    print(f"  {ts}  {t}")
                continue

            if task.lower() == "findings":
                from memory_engine import get_findings
                findings = get_findings()[-5:]
                if not findings:
                    print("  No findings yet.")
                for f in findings:
                    print(f"  {str(f)[:200]}\n")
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
