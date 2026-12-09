#!/usr/bin/env python3
"""Exercise concurrent settings launches with fake browser openers only."""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

BASE = Path(__file__).resolve().parents[1]
SCRIPTS = BASE / "short-drama-studio/scripts"
sys.path.insert(0, str(SCRIPTS))
import setup_ui
import mcp_server
import studio


def stop_server(state_file):
    state = studio.read(state_file)
    os.kill(state["pid"], signal.SIGTERM)
    deadline = time.monotonic() + 5
    while setup_ui.healthy_session(state_file) is not None:
        if time.monotonic() >= deadline:
            raise AssertionError("Fixture server did not stop")
        time.sleep(.05)


def main():
    with tempfile.TemporaryDirectory(prefix="studio-setup-check-") as temp:
        root = Path(temp)
        state_file = root / "setup-session.json"
        original_home = os.environ.get("SHORT_DRAMA_HOME")
        os.environ["SHORT_DRAMA_HOME"] = str(root)
        env = dict(os.environ, PYTHONPATH=str(SCRIPTS))
        # Every child substitutes the OS browser launcher before starting work.
        code = """
import json
from pathlib import Path
import models, setup_ui
def fake_open(url):
    with (models.home() / 'browser-requests.txt').open('a') as f:
        f.write('open\\n')
    return True
setup_ui.webbrowser.open = fake_open
print(json.dumps(setup_ui.launch(open_browser=True)))
"""
        children = []
        try:
            children = [subprocess.Popen([sys.executable, "-c", code], env=env,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(6)]
            results = []
            for child in children:
                out, err = child.communicate(timeout=20)
                assert child.returncode == 0, err
                results.append(json.loads(out))
            assert len({r["url"] for r in results}) == 1
            assert sum(r["browser_action"] == "open_requested" for r in results) == 1
            assert sum(r["browser_action"] == "reused" for r in results) == 5
            assert (root / "browser-requests.txt").read_text().splitlines() == ["open"]
            with patch.object(setup_ui.webbrowser, "open", return_value=True) as opener:
                result = setup_ui.launch(open_browser=True)
                assert result["browser_action"] == "reused"
                response = mcp_server.respond({"method": "tools/call", "params": {"name": "studio_setup", "arguments": {}}})
                assert not response.get("isError")
                assert json.loads(response["content"][0]["text"])["browser_action"] == "reused"
                assert setup_ui.launch()["browser_action"] == "not_requested"
                opener.assert_not_called()
                response = mcp_server.respond({"method": "tools/call", "params": {"name": "studio_setup", "arguments": {"reopen": True}}})
                assert json.loads(response["content"][0]["text"])["browser_action"] == "open_requested"
                opener.assert_called_once()
            with patch.object(setup_ui.webbrowser, "open", return_value=False) as opener:
                assert setup_ui.launch(reopen=True)["browser_action"] == "manual_link"
                assert setup_ui.launch(open_browser=True)["browser_action"] == "reused"
                opener.assert_called_once()
            # The real CLI may be used here because the existing open is suppressed.
            for command in ([sys.executable, str(SCRIPTS / "setup_ui.py"), "--open"],
                            ["node", str(BASE / "bin/studio.cjs"), "setup"]):
                result = subprocess.run(command, env=env, capture_output=True, text=True, check=True, timeout=10)
                assert json.loads(result.stdout)["browser_action"] == "reused"
            old_url = results[0]["url"]
            stop_server(state_file)
            with patch.object(setup_ui.webbrowser, "open", return_value=True) as opener:
                restarted = setup_ui.launch(open_browser=True)
                assert restarted["url"] != old_url and restarted["browser_action"] == "open_requested"
                opener.assert_called_once()
            assert state_file.stat().st_mode & 0o777 == 0o600
            assert not (root / "config.json").exists() and not (root / "secrets.json").exists()
        finally:
            for child in children:
                if child.poll() is None:
                    child.kill(); child.communicate(timeout=5)
            if state_file.exists() and setup_ui.healthy_session(state_file) is not None:
                stop_server(state_file)
            if original_home is None:
                os.environ.pop("SHORT_DRAMA_HOME", None)
            else:
                os.environ["SHORT_DRAMA_HOME"] = original_home
    print(json.dumps({"passed": True, "real_browser_opens": 0, "checks": [
        "six concurrent launches reuse one URL and make one browser request",
        "MCP, Python CLI and Node CLI suppress duplicate opens",
        "explicit reopen permits one request; failed opening offers a manual link without retry",
        "dead settings server is replaced; session permissions retained; no model configuration created"
    ]}, indent=2))


if __name__ == "__main__":
    main()
