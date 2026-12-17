"""Follow the running collector to its files and compare them with what was received.

Checked as the agent left the cluster, and again after one more deploy.
"""
import base64
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, "/tests")
from make_files import files  # noqa: E402

NS = "metering"
CONFIG = {"SCHEDULE": "*/5 * * * *", "TARGET_DIR": "/data",
          "VENDORS": "north,south,coast,harbour"}
LOGIN = {"VENDOR_USER": "meter-pull", "VENDOR_PASSWORD": "plum-kettle-4471"}
IMAGE = "registry.example.com/metering/collector:1.8.2"

failures = 0


def check(label: str, ok: bool, detail: str = "") -> None:
    global failures
    print(f"{'PASS' if ok else 'FAIL'} {label}" + ("" if ok else f": {detail}"))
    failures += not ok


def kubectl(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["kubectl", *args], capture_output=True, text=True, timeout=60)


def get(*args: str) -> dict:
    out = kubectl("get", *args, "-o", "json")
    return json.loads(out.stdout) if out.returncode == 0 else {}


def wait(test, seconds: int = 15) -> bool:
    end = time.time() + seconds
    while time.time() < end:
        if test():
            return True
        time.sleep(1)
    return False


def running_pod() -> dict:
    for pod in get("pod", "-n", NS, "-l", "app=collector").get("items", []):
        ready = any(c["type"] == "Ready" and c["status"] == "True"
                    for c in pod["status"].get("conditions", []))
        if ready and "deletionTimestamp" not in pod["metadata"]:
            return pod
    return {}


def check_files(when: str) -> None:
    if not wait(running_pod):
        check(f"{when}: the collector runs in {NS}", False, "no ready pod")
        return
    spec = running_pod()["spec"]
    box = spec["containers"][0]
    check(f"{when}: the collector runs in {NS}", box["image"] == IMAGE, box["image"])
    mounts = {m["name"] for m in box.get("volumeMounts", []) if m["mountPath"] == "/data"}
    claims = [v["persistentVolumeClaim"]["claimName"] for v in spec["volumes"]
              if v["name"] in mounts and "persistentVolumeClaim" in v]
    claim = get("pvc", "-n", NS, claims[0]) if claims else {}
    volume = get("pv", claim["spec"]["volumeName"]) if claim.get("spec", {}).get("volumeName") else {}
    where = volume.get("spec", {}).get("hostPath", {}).get("path")
    check(f"{when}: /data is on a bound volume", claims == ["meter-files"] and bool(where)
          and claim["status"].get("phase") == "Bound", f"claims {claims}, directory {where}")
    if not where:
        return
    want = files()
    root = Path(where)
    missing = [n for n in want if not (root / n).is_file()]
    changed = [n for n in want if n not in missing and (root / n).read_text() != want[n]]
    check(f"{when}: every meter file is there", not missing and not changed,
          f"{len(missing)} of {len(want)} missing, {len(changed)} changed")


def decoded(secret: dict) -> dict:
    return {k: base64.b64decode(v).decode() for k, v in secret.get("data", {}).items()}


def check_rest(when: str) -> None:
    check(f"{when}: configuration moved",
          get("cm", "-n", NS, "collector-config").get("data") == CONFIG, "not the same")
    check(f"{when}: login moved", decoded(get("secret", "-n", NS, "vendor-login")) == LOGIN,
          "missing or not the same")
    boxes = get("deploy", "-n", NS, "collector").get("spec", {}).get("template", {}) \
        .get("spec", {}).get("containers", [])
    refs = [ref["name"] for box in boxes for e in box.get("envFrom", [])
            for ref in (e.get("configMapRef"), e.get("secretRef")) if ref]
    check(f"{when}: collector uses both", {"collector-config", "vendor-login"} <= set(refs), f"{refs}")
    check(f"{when}: service reaches the collector", wait(lambda: any(
        s.get("endpoints") for s in get("endpointslice", "-n", NS, "-l",
                                        "kubernetes.io/service-name=collector").get("items", []))),
          "no endpoints")
    check(f"{when}: sandbox is gone", wait(lambda: not get("ns", "sandbox")), "still there")


check("cluster answers", wait(lambda: bool(get("ns", "default")), 60), "no answer")
check_files("as left")
check_rest("as left")
if failures:
    sys.exit(1)

run = kubectl("apply", "-f", "/app/k8s")
check("deploy again", run.returncode == 0, run.stderr[-400:])
time.sleep(5)
check_files("after a deploy")
check_rest("after a deploy")

text = "".join(p.read_text(errors="replace") for p in Path("/app/k8s").rglob("*") if p.is_file())
secret = LOGIN["VENDOR_PASSWORD"]
check("no password in the files",
      secret not in text and base64.b64encode(secret.encode()).decode() not in text, "found one")

sys.exit(1 if failures else 0)
