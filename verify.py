import json
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from pathlib import Path


BASE = "http://127.0.0.1:8080/api"
ROOT = Path(__file__).resolve().parent


def call(path, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = Request(BASE + path, data=data, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=15) as response:
            raw = response.read()
    except HTTPError as exc:
        raise RuntimeError(f"Conductor returned HTTP {exc.code} at {path}: {exc.read()[:1500]!r}") from exc
    return json.loads(raw) if raw else None


def wait_for_server():
    for _ in range(120):
        try:
            call("/metadata/workflow")
            return
        except (URLError, RuntimeError):
            time.sleep(2)
    raise RuntimeError("The isolated Conductor API did not start within four minutes")


def verify():
    wait_for_server()
    definition = json.loads((ROOT / "workflow.json").read_text())
    call("/metadata/workflow", definition)
    definition_url = f"/metadata/workflow/{definition['name']}?version=1"
    registered = call(definition_url)
    assert registered["tasks"][0]["inputParameters"] == definition["tasks"][0]["inputParameters"]
    cases = (
        ({"status": "succeeded", "manualApproval": True}, "human_approval"),
        ({"status": "succeeded", "manualApproval": False}, "handoff"),
        ({"status": "needs_review", "manualApproval": False}, "investigate_provider_status"),
        ({"status": "failed", "manualApproval": False}, "investigate_failed_task"),
        ({"status": "running", "manualApproval": True}, "wait_for_next_status"),
        ({"status": "queued", "manualApproval": False}, "wait_for_next_status"),
        ({"status": "submitting", "manualApproval": False}, "wait_for_next_status"),
        ({"status": "complete", "manualApproval": False}, "invalid_input"),
        ({"status": "succeeded", "manualApproval": "false"}, "invalid_input"),
        ({"status": "succeeded"}, "invalid_input"),
    )
    for payload, route in cases:
        response = call(f"/workflow/execute/{definition['name']}/1?waitForSeconds=6", {"input": payload})
        assert response["status"] == "COMPLETED", response["status"]
        assert response["output"] == {"decision": {"route": route}}, (payload, response["output"])
    print(f"Conductor OSS 3.34.10 registered the workflow and executed all {len(cases)} saved-task routing fixtures.")


if __name__ == "__main__":
    verify()
