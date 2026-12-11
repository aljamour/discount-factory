"""Runner til Discount Factory (Basic B).

Et lille HTTP-program, som n8n kalder. Runneren gør kun det, n8n ikke kan:
den gør branchen issue-N klar i sin egen kopi af repoet, starter coding agenten
med prompten, pusher branchen og gemmer resultatet: done, question eller stuck.

Endpoints (alle svar er JSON):
  GET  /health               -> {"ok": true, "running": <issue-nummer eller null>}
  POST /tasks                -> start en opgave: {"number", "title", "prompt"}
                                202 = startet, 409 = runneren er optaget
  GET  /results              -> liste over færdige resultater, som n8n ikke har kvitteret for
  POST /results/<n>/ack      -> n8n har behandlet resultatet for issue n

Kun Python-standardbiblioteket bruges. Start: python runner/runner.py
"""

import json
import os
import re
import subprocess
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

# 127.0.0.1: kun din egen maskine (og n8n via host.docker.internal) kan kalde runneren.
HOST = os.environ.get("RUNNER_HOST", "127.0.0.1")
PORT = int(os.environ.get("RUNNER_PORT", "8765"))
REPO_URL = os.environ.get("RUNNER_REPO_URL", "https://github.com/aljamour/discount-factory.git")
WORKSPACE = Path(os.environ.get("RUNNER_WORKSPACE", Path.home() / "factory-workspace"))
STATE_FILE = Path(os.environ.get("RUNNER_STATE", WORKSPACE.parent / "factory-runner-results.json"))
TIMEOUT = int(os.environ.get("RUNNER_TIMEOUT", str(30 * 60)))

# Hvad agenten må uden et menneske (hvidliste). Alt andet afvises automatisk i -p-tilstand.
ALLOWED_TOOLS = [
    "Read", "Edit", "Write", "Glob", "Grep",
    "Bash(python -m pytest:*)", "Bash(pytest:*)",
    "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)",
    "Bash(git add:*)", "Bash(git commit:*)",
]
DISALLOWED_TOOLS = ["Bash(git push:*)", "WebFetch", "WebSearch"]


def agent_command():
    """Kommandoen der starter agenten. Prompten sendes på stdin.

    RUNNER_AGENT_CMD (en JSON-liste) kan erstatte Claude Code, fx med en falsk agent i tests.
    """
    custom = os.environ.get("RUNNER_AGENT_CMD")
    if custom:
        return json.loads(custom)
    return ["claude", "-p", "--output-format", "json", "--permission-mode", "acceptEdits",
            "--allowedTools", *ALLOWED_TOOLS, "--disallowedTools", *DISALLOWED_TOOLS]


STATUS_RE = re.compile(r"^\s*\**STATUS:\s*(DONE|QUESTION|STUCK)\b\s*:?\s*(.*?)\**\s*$", re.IGNORECASE)


def parse_status(text):
    """Finder agentens sidste STATUS-linje. Returnerer (status, besked, resumé før linjen)."""
    lines = text.strip().splitlines()
    for i in range(len(lines) - 1, -1, -1):
        m = STATUS_RE.match(lines[i])
        if m:
            summary = "\n".join(lines[:i]).strip()
            return m.group(1).lower(), m.group(2).strip(), summary
    return None, "", text.strip()


def agent_text(stdout):
    """Claude Code med --output-format json giver {"result": "..."}. Ellers bruges rå tekst."""
    try:
        data = json.loads(stdout)
        if isinstance(data, dict) and "result" in data:
            return str(data["result"])
    except (json.JSONDecodeError, TypeError):
        pass
    return stdout


def git(*args, check=True):
    r = subprocess.run(["git", *args], cwd=WORKSPACE, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} fejlede: {r.stderr.strip()}")
    return r.stdout.strip()


def prepare_branch(number):
    """Gør branchen issue-N klar i runnerens egen kopi af repoet (ikke din arbejdsmappe)."""
    branch = f"issue-{number}"
    if not (WORKSPACE / ".git").exists():
        WORKSPACE.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", REPO_URL, str(WORKSPACE)], check=True,
                       capture_output=True, text=True)
    git("fetch", "origin", "--prune")
    git("reset", "--hard")
    git("clean", "-fd")
    # Findes branchen allerede (agenten har stillet et spørgsmål før), fortsættes derfra.
    remote_exists = bool(git("ls-remote", "--heads", "origin", branch))
    git("switch", "-C", branch, f"origin/{branch}" if remote_exists else "origin/main")
    return branch


def run_agent(prompt):
    """Starter agenten og stopper den efter TIMEOUT sekunder. Returnerer (tekst, fejl)."""
    try:
        r = subprocess.run(agent_command(), cwd=WORKSPACE, input=prompt, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return "", f"Agenten blev stoppet efter {TIMEOUT // 60} minutter."
    except FileNotFoundError as e:
        return "", f"Kunne ikke starte agenten: {e}"
    if r.returncode != 0 and not r.stdout.strip():
        return "", f"Agenten fejlede (exit {r.returncode}): {r.stderr.strip()[-500:]}"
    return agent_text(r.stdout), None


def run_task(task):
    """Hele forløbet for én opgave. Kører i baggrunden og ender altid med et resultat."""
    number, title = task["number"], task["title"]
    branch = f"issue-{number}"
    try:
        branch = prepare_branch(number)
        text, error = run_agent(task["prompt"])
        if error:
            status, message, summary = "stuck", error, ""
        else:
            status, message, summary = parse_status(text)
            if status is None:
                status, message = "stuck", "Agenten afsluttede uden en STATUS-linje."
        ahead = int(git("rev-list", "--count", f"origin/main..{branch}"))
        if status == "done" and ahead == 0:
            status, message = "stuck", "Agenten skrev DONE, men lavede ingen commits."
        if ahead > 0 and status in ("done", "question"):
            git("push", "-u", "origin", branch)  # kun runneren pusher
    except Exception as e:  # noqa: BLE001 - alt der går galt, bliver til Stuck
        status, message, summary = "stuck", f"Runneren fejlede: {e}", ""
    store.add({"number": number, "title": title, "status": status, "message": message,
               "summary": summary, "branch": branch,
               "finished_at": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    store.running = None


class Store:
    """Resultater gemmes i en fil, så de ikke går tabt, hvis runneren genstartes."""

    def __init__(self, path):
        self.path = Path(path)
        self.lock = threading.Lock()
        self.running = None
        self.results = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else []

    def _save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.results, ensure_ascii=False, indent=2), encoding="utf-8")

    def add(self, result):
        with self.lock:
            self.results = [r for r in self.results if r["number"] != result["number"]] + [result]
            self._save()

    def ack(self, number):
        with self.lock:
            before = len(self.results)
            self.results = [r for r in self.results if r["number"] != number]
            self._save()
            return len(self.results) < before

    def try_start(self, number):
        with self.lock:
            if self.running is not None:
                return False
            self.running = number
            return True


store = Store(STATE_FILE)


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            return self._send(200, {"ok": True, "running": store.running})
        if self.path == "/results":
            return self._send(200, store.results)  # en liste: n8n laver ét item pr. resultat
        self._send(404, {"error": "ukendt adresse"})

    def do_POST(self):
        if self.path == "/tasks":
            try:
                length = int(self.headers.get("Content-Length", 0))
                task = json.loads(self.rfile.read(length).decode("utf-8"))
                task["number"] = int(task["number"])
                assert task.get("prompt") and task.get("title")
            except Exception:  # noqa: BLE001
                return self._send(400, {"error": "forventer JSON med number, title og prompt"})
            if not store.try_start(task["number"]):
                return self._send(409, {"error": f"runneren arbejder allerede på #{store.running}"})
            threading.Thread(target=run_task, args=(task,), daemon=True).start()
            return self._send(202, {"status": "started", "number": task["number"]})
        m = re.fullmatch(r"/results/(\d+)/ack", self.path)
        if m:
            return self._send(200, {"acked": store.ack(int(m.group(1)))})
        self._send(404, {"error": "ukendt adresse"})

    def log_message(self, fmt, *args):
        print(f"[runner] {self.address_string()} {fmt % args}", flush=True)


def main():
    print(f"[runner] lytter på {HOST}:{PORT}, arbejdsmappe {WORKSPACE}", flush=True)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
