"""PreToolUse hook: block secret and login files, drops, production and pushes to main.

Reads the tool call as JSON on stdin. Exit code 2 blocks it.
shortcut: matches the command text, so a harmless mention (a grep for "drop table")
is blocked too, and a command built at run time gets through. The real limit is
that the agent's own account has no rights on production.
"""

# macOS runs this with its own Python 3.9, which cannot read "str | None" without it.
from __future__ import annotations

import json
import re
import subprocess
import sys

# Google logins: the folder gcloud keeps them in, key files, and the CI login file.
GOOGLE_LOGIN = (
    r"\.config/gcloud\b|application_default_credentials"
    r"|service[-_]account[\w.-]*\.json|gha-creds-[\w.-]*\.json"
)

SECRET_PATH = re.compile(
    r"((^|[/*])\.env(?!\.example\b)([.*?-]|$)|\.pem$|(^|/)id_(rsa|ed25519)$"
    rf"|{GOOGLE_LOGIN})"
)

COMMAND_RULES = [
    (GOOGLE_LOGIN, "Google login file"),
    (r"--target[\s=]+['\"]?prod\b", "production target"),
    (r"\bdbt\b[^;&|\n]*\s-t[\s=]*['\"]?prod\b", "production target"),
    (r"\bterraform\b[^;&|\n]*\s(apply|destroy)\b", "Terraform change"),
    (r"\bgcloud\b[^;&|\n]*\sauth\b[^;&|\n]*\slogin\b", "Google login"),
    (
        r"(^|[\s/:='\"<*])\.env(?!\.example\b)($|[\s.*?'\";|&)<>-])",
        "secret file",
    ),
    (r"\bbq\b[^;&|\n]*\srm\b", "drop"),
    (
        r"\b(drop\s+((materialized|external|snapshot)\s+)?(table|schema|catalog|database|view|volume)|truncate\s+table)\b",
        "drop",
    ),
    (
        r"\bgit\b[^;&|\n]*\bpush\b[^;&|\n]*\s(--force|--mirror|-[a-z]*f|\+\S)",
        "force push",
    ),
    (r"\bgit\b[^;&|\n]*\bpush\b[^;&|\n]*\s--all\b", "push to main"),
    (
        r"\bgit\s+(checkout|switch)\s+main\b(?!.*\b(checkout|switch)\b)"
        r".*\bgit\b[^;&|\n]*\bpush\b",
        "push to main",
    ),
    (
        r"\bgit\b[^;&|\n]*\bpush\b[^;&|\n]*(\s|:)\+?(refs/heads/)?main($|[\s'\";|&)<>])",
        "push to main",
    ),
]


def current_branch(cwd: str) -> str:
    result = subprocess.run(
        ["git", "branch", "--show-current"],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip()


def reason_to_block(tool: str, tool_input: dict, branch: str) -> str | None:
    if tool == "Bash":
        command = tool_input.get("command", "").replace("\\\n", " ")
        for pattern, reason in COMMAND_RULES:
            if re.search(pattern, command, re.IGNORECASE):
                return reason
        if branch == "main" and re.search(r"\bgit\b[^;&|\n]*\bpush\b", command):
            return "push to main"
        return None
    for key in ("file_path", "notebook_path", "path", "glob"):
        if SECRET_PATH.search(str(tool_input.get(key, ""))):
            return "secret file"
    return None


def main() -> None:
    call = json.load(sys.stdin)
    reason = reason_to_block(
        call.get("tool_name", ""),
        call.get("tool_input", {}),
        current_branch(call.get("cwd") or "."),
    )
    if reason:
        print(f"Blocked by the project hook: {reason}.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
