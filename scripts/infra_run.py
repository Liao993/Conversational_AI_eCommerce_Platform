"""Terraform in GitHub Actions (1.4): `plan` shows a change, `apply` makes that change.

The repo and its logs are public, so no output of Terraform is printed before the
billing account id and email addresses are taken out. No plan file leaves the runner:
`apply` plans again and stops unless the change has the same digest as the one shown.
"""

import hashlib
import json
import os
import re
import subprocess
import sys

PRIVATE = re.compile(
    r"\b[0-9A-F]{6}-[0-9A-F]{6}-[0-9A-F]{6}\b"  # billing account id
    # Any email address, except the service accounts, which are in the code anyway.
    r"|[\w.+-]+(?:@|%40)(?![\w.-]*gserviceaccount\.com)[\w-]+(?:\.[\w-]+)+"
)


def redact(text: str) -> str:
    return PRIVATE.sub("(hidden)", text)


def digest(plan: dict) -> str:
    """A fingerprint of what would change, and of nothing else."""
    changes = [
        item
        for item in plan.get("resource_changes", [])
        if item["change"]["actions"] != ["no-op"]
    ]
    text = json.dumps([changes, plan.get("output_changes", {})], sort_keys=True)
    # Hashed after hiding: the digest is in the public log and must not allow a guess.
    return hashlib.sha256(redact(text).encode()).hexdigest()


def terraform(*args: str, quiet: bool = False) -> str:
    result = subprocess.run(
        ["bash", "scripts/terraform.sh", "-chdir=infra", *args],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        print(redact(result.stdout + result.stderr))
        sys.exit(f"FAILED: terraform {args[0]}")
    if not quiet:
        print(redact(result.stdout + result.stderr))
    return result.stdout


def append(variable: str, text: str) -> None:
    with open(os.environ.get(variable, os.devnull), "a") as file:
        file.write(text + "\n")


def main(mode: str) -> None:
    # Only `apply` takes the lock: sa-plan may not write the state bucket.
    lock = [] if mode == "apply" else ["-lock=false"]
    terraform("init", "-input=false", "-lockfile=readonly", "-no-color")
    terraform("plan", "-input=false", "-no-color", "-out=tfplan", *lock)
    shown = redact(terraform("show", "-no-color", "tfplan", quiet=True))
    found = digest(json.loads(terraform("show", "-json", "tfplan", quiet=True)))
    append(
        "GITHUB_STEP_SUMMARY",
        f"## Terraform {mode}: the change\n\n```text\n{shown}\n```",
    )
    if mode == "plan":
        append("GITHUB_OUTPUT", f"digest={found}")
        return
    if found != os.environ.get("PLAN_DIGEST"):
        sys.exit(
            "FAILED: this is not the change that was shown. Nothing was applied. "
            "Start a new run and read its plan."
        )
    terraform("apply", "-input=false", "-no-color", "tfplan")


if __name__ == "__main__":
    if sys.argv[1:] not in (["plan"], ["apply"]):
        sys.exit("Usage: infra_run.py plan|apply")
    main(sys.argv[1])
