import argparse, datetime, hashlib, json, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent
def main():
    p = argparse.ArgumentParser()
    p.add_argument("checklist", type=pathlib.Path)
    p.add_argument("command", nargs=argparse.REMAINDER)
    a = p.parse_args()
    raw = (ROOT / "video_rules.json").read_bytes()
    rules = json.loads(raw)["rules"]
    print(json.dumps(rules, ensure_ascii=False, indent=2), flush=True)
    data = json.loads(a.checklist.read_text(encoding="utf-8"))
    digest = hashlib.sha256(raw).hexdigest()
    checks = data.get("checks", {})
    missing = [k for k in rules if not isinstance(checks.get(k), dict) or checks[k].get("confirmed") is not True or not str(checks[k].get("evidence", "")).strip()]
    if data.get("rules_sha256") != digest:
        missing.append("rules_sha256")
    if not a.command:
        missing.append("render_command")
    record = {"time":datetime.datetime.now(datetime.timezone.utc).isoformat(),"rules_sha256":digest,"missing":missing,"checks":checks,"stage":"preflight"}
    with open(ROOT / "video_review.jsonl","a",encoding="utf-8") as f:
        f.write(json.dumps(record,ensure_ascii=False)+"\n")
    if missing:
        print("BLOCKED:", ", ".join(missing), file=sys.stderr)
        return 2
    return subprocess.call(a.command)
if __name__ == "__main__":
    sys.exit(main())
