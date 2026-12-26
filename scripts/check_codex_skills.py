"""Optional Codex discovery probe: no agent turn, model request or Git command."""

from __future__ import annotations

import json
import os
import selectors
import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    executable = shutil.which("codex")
    if not executable:
        print("NOT RUN: Codex is not installed; the shared workflow does not require it")
        return 2
    proc = subprocess.Popen(
        [executable, "app-server", "--listen", "stdio://"],
        cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    pending = b""
    selector = selectors.DefaultSelector()
    selector.register(proc.stdout, selectors.EVENT_READ)

    def send(message: dict) -> None:
        proc.stdin.write((json.dumps(message) + "\n").encode())
        proc.stdin.flush()

    def response(request_id: int) -> dict:
        nonlocal pending
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            while b"\n" in pending:
                raw, pending = pending.split(b"\n", 1)
                if not raw:
                    continue
                message = json.loads(raw)
                if message.get("id") == request_id:
                    if "error" in message:
                        raise RuntimeError(f"Codex discovery API rejected request: {message['error']}")
                    return message["result"]
            if not selector.select(max(0, deadline - time.monotonic())):
                break
            chunk = os.read(proc.stdout.fileno(), 65536)
            if not chunk:
                raise RuntimeError("Codex app-server exited before discovery completed")
            pending += chunk
        raise TimeoutError("Codex discovery timed out")

    try:
        send({"id": 1, "method": "initialize", "params": {
            "clientInfo": {"name": "workflow_discovery_check", "version": "1.0"},
        }})
        response(1)
        send({"method": "initialized", "params": {}})
        send({"id": 2, "method": "skills/list", "params": {
            "cwds": [str(ROOT)], "forceReload": True,
        }})
        result = response(2)
        skills = [skill for entry in result.get("data", []) for skill in entry.get("skills", [])]
        for name in ("focus-session", "git-workflow"):
            expected = ROOT / f".agents/skills/{name}/SKILL.md"
            matches = [skill for skill in skills if skill.get("name") == name and Path(skill.get("path", "")).resolve() == expected.resolve()]
            if len(matches) != 1 or matches[0].get("enabled") is False:
                raise RuntimeError(f"Canonical skill not uniquely enabled in Codex: {name}")
            print(f"PASS: Codex discovers {expected.relative_to(ROOT)}")
        print("No agent thread/turn, model generation or Git operation was requested")
        return 0
    except (RuntimeError, TimeoutError, ValueError, OSError) as exc:
        print(f"FAIL: {exc}")
        return 1
    finally:
        selector.close()
        proc.stdin.close()
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


if __name__ == "__main__":
    raise SystemExit(main())
