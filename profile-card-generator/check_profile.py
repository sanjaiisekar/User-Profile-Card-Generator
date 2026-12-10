"""Send every case in test_inputs.json to the running server and check replies.

Usage:  python check_profile.py [base_url]   (default http://127.0.0.1:5000)
"""
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000"
CASES = json.loads((Path(__file__).parent / "test_inputs.json").read_text(encoding="utf-8"))


def post(raw_body):
    req = urllib.request.Request(
        BASE + "/profile",
        data=raw_body.encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as err:
        return err.code, json.loads(err.read() or b"{}")


def main():
    passed = 0
    for case in CASES:
        body = case.get("body")
        if isinstance(body, dict) and body.get("bio") == "BIO_281":
            body = dict(body, bio="x" * 281)
        raw = case["raw"] if "raw" in case else json.dumps(body)

        try:
            status, reply = post(raw)
        except urllib.error.URLError as err:
            print(f"Cannot reach {BASE}: {err.reason}. Start the server with: python app.py")
            sys.exit(2)

        problems = []
        if status != case["expect"]:
            problems.append(f"status {status}, expected {case['expect']}")
        if status == 201:
            profile = reply.get("profile", {})
            if "expect_bio" in case and profile.get("bio") != case["expect_bio"]:
                problems.append(f"bio {profile.get('bio')!r}, expected {case['expect_bio']!r}")
            if "expect_name" in case and profile.get("name") != case["expect_name"]:
                problems.append(f"name {profile.get('name')!r}, expected {case['expect_name']!r}")
        if "expect_error" in case and case["expect_error"] not in reply.get("errors", {}):
            problems.append(f"no error for {case['expect_error']!r} in {reply}")

        if problems:
            print(f"FAIL  {case['label']}: " + "; ".join(problems))
        else:
            passed += 1
            print(f"PASS  {case['label']}")

    print(f"\n{passed}/{len(CASES)} passed")
    sys.exit(0 if passed == len(CASES) else 1)


if __name__ == "__main__":
    main()
