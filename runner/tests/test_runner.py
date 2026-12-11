"""Tests af runneren. Claude Code erstattes af en falsk agent, og GitHub af et lokalt git-repo."""

import json
import subprocess
import sys
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import runner  # noqa: E402

FAKE_AGENT = """
import subprocess, sys, time
prompt = sys.stdin.read()
mode = sys.argv[1]
if mode == "sleep":
    time.sleep(10)
if mode in ("done", "question"):
    open("app_change.txt", "w").write(prompt[:20])
    subprocess.run(["git", "add", "."], check=True)
    subprocess.run(["git", "commit", "-q", "-m", "agent"], check=True)
if mode == "done":
    print("Resume: lavede app_change.txt\\n\\nSTATUS: DONE")
elif mode == "question":
    print("STATUS: QUESTION: Skal prisen vaere i oere?")
elif mode == "nocommit":
    print("STATUS: DONE")
elif mode == "nostatus":
    print("Jeg er faerdig, tror jeg.")
"""


def sh(*args, cwd):
    subprocess.run(list(args), cwd=cwd, check=True, capture_output=True)


@pytest.fixture
def setup(tmp_path, monkeypatch):
    """Et 'GitHub'-repo (bare) med en main-branch, og en runner der bruger det."""
    for k, v in {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                 "GIT_COMMITTER_EMAIL": "t@t"}.items():
        monkeypatch.setenv(k, v)
    remote = tmp_path / "remote.git"
    sh("git", "init", "-q", "--bare", "-b", "main", str(remote), cwd=tmp_path)
    seed = tmp_path / "seed"
    sh("git", "clone", "-q", str(remote), str(seed), cwd=tmp_path)
    (seed / "README.md").write_text("hej")
    sh("git", "add", ".", cwd=seed)
    sh("git", "commit", "-q", "-m", "start", cwd=seed)
    sh("git", "push", "-q", "origin", "HEAD:main", cwd=seed)

    agent = tmp_path / "fake_agent.py"
    agent.write_text(FAKE_AGENT)
    monkeypatch.setattr(runner, "REPO_URL", str(remote))
    monkeypatch.setattr(runner, "WORKSPACE", tmp_path / "workspace")
    monkeypatch.setattr(runner, "store", runner.Store(tmp_path / "results.json"))

    def use(mode):
        monkeypatch.setenv("RUNNER_AGENT_CMD", json.dumps([sys.executable, str(agent), mode]))
    return remote, use


def run(number=7):
    runner.store.running = number
    runner.run_task({"number": number, "title": "Test", "prompt": "Lav en lille ændring"})
    return runner.store.results[-1]


def remote_branches(remote):
    out = subprocess.run(["git", "branch", "--list"], cwd=remote, capture_output=True, text=True)
    return out.stdout


# --- parse_status ---------------------------------------------------------------

def test_parse_status_done_with_summary():
    assert runner.parse_status("Resume her\n\nSTATUS: DONE") == ("done", "", "Resume her")


def test_parse_status_question_keeps_question():
    status, message, _ = runner.parse_status("noget\nSTATUS: QUESTION: Hvilken butik?")
    assert (status, message) == ("question", "Hvilken butik?")


def test_parse_status_uses_last_status_line_and_allows_bold():
    text = "STATUS: QUESTION: gammel\nmere arbejde\n**STATUS: STUCK: tests fejler**"
    assert runner.parse_status(text)[:2] == ("stuck", "tests fejler")


def test_parse_status_without_status_line():
    assert runner.parse_status("ingen status")[0] is None


def test_agent_text_reads_claude_json():
    assert runner.agent_text(json.dumps({"result": "STATUS: DONE"})) == "STATUS: DONE"
    assert runner.agent_text("rå tekst") == "rå tekst"


# --- hele forløbet -----------------------------------------------------------------

def test_done_pushes_branch_and_reports_done(setup):
    remote, use = setup
    use("done")
    result = run()
    assert result["status"] == "done"
    assert result["summary"] == "Resume: lavede app_change.txt"
    assert "issue-7" in remote_branches(remote)
    assert runner.store.running is None


def test_question_is_reported_and_work_is_pushed(setup):
    remote, use = setup
    use("question")
    result = run()
    assert (result["status"], result["message"]) == ("question", "Skal prisen vaere i oere?")
    assert "issue-7" in remote_branches(remote)


def test_restart_continues_on_existing_branch(setup):
    remote, use = setup
    use("question")
    run()
    use("nocommit")  # anden kørsel: ingen nye commits, men branchen har allerede én
    assert run()["status"] == "done"


def test_done_without_commits_is_stuck(setup):
    _, use = setup
    use("nocommit")
    result = run()
    assert result["status"] == "stuck"
    assert "ingen commits" in result["message"]


def test_missing_status_line_is_stuck(setup):
    _, use = setup
    use("nostatus")
    assert run()["status"] == "stuck"


def test_timeout_is_stuck(setup, monkeypatch):
    _, use = setup
    use("sleep")
    monkeypatch.setattr(runner, "TIMEOUT", 1)
    result = run()
    assert result["status"] == "stuck"
    assert "stoppet" in result["message"]


def test_results_survive_restart_and_ack_removes(setup, tmp_path):
    _, use = setup
    use("done")
    run()
    reloaded = runner.Store(tmp_path / "results.json")
    assert [r["number"] for r in reloaded.results] == [7]
    assert reloaded.ack(7) is True
    assert runner.Store(tmp_path / "results.json").results == []


# --- HTTP ------------------------------------------------------------------------

def test_http_rejects_second_task_while_busy(setup):
    server = ThreadingHTTPServer(("127.0.0.1", 0), runner.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        runner.store.running = 3
        body = json.dumps({"number": 4, "title": "x", "prompt": "y"}).encode()
        with pytest.raises(urllib.error.HTTPError) as err:
            urllib.request.urlopen(urllib.request.Request(f"{url}/tasks", data=body, method="POST"))
        assert err.value.code == 409
        health = json.load(urllib.request.urlopen(f"{url}/health"))
        assert health == {"ok": True, "running": 3}
        assert json.load(urllib.request.urlopen(f"{url}/results")) == []
    finally:
        server.shutdown()
