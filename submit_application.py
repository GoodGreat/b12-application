#!/usr/bin/env python3
import hashlib
import hmac
import json
import os
import sys
from datetime import datetime, timezone
from urllib import error, request


SUBMISSION_URL = "https://b12.io/apply/submission"
REQUIRED_FIELDS = (
    "name",
    "email",
    "resume_link",
    "repository_link",
    "action_run_link",
)


def env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def iso8601_utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def build_payload() -> dict[str, str]:
    payload = {
        "action_run_link": env("B12_ACTION_RUN_LINK"),
        "email": env("B12_EMAIL"),
        "name": env("B12_NAME"),
        "repository_link": env("B12_REPOSITORY_LINK"),
        "resume_link": env("B12_RESUME_LINK"),
        "timestamp": iso8601_utc_now(),
    }
    missing = [field for field in REQUIRED_FIELDS if not payload.get(field)]
    if missing:
        raise ValueError(f"Missing required payload fields: {', '.join(missing)}")
    return payload


def canonical_body(payload: dict[str, str]) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def signature(body: bytes, secret: str) -> str:
    digest = hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def submit() -> str:
    payload = build_payload()
    body = canonical_body(payload)
    secret = env("B12_SIGNING_SECRET")
    http_request = request.Request(
        SUBMISSION_URL,
        data=body,
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "X-Signature-256": signature(body, secret),
        },
        method="POST",
    )

    try:
        with request.urlopen(http_request, timeout=30) as response:
            response_body = response.read().decode("utf-8")
    except error.HTTPError as exc:
        response_body = exc.read().decode("utf-8", errors="replace")
        raise ValueError(f"HTTP {exc.code}: {response_body}") from exc
    except error.URLError as exc:
        raise ValueError(f"Network error: {exc.reason}") from exc

    data = json.loads(response_body)
    if not data.get("success") or "receipt" not in data:
        raise ValueError(f"Unexpected response body: {response_body}")

    return str(data["receipt"])


def main() -> int:
    try:
        receipt = submit()
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        return 1

    print(f"Submission receipt: {receipt}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
