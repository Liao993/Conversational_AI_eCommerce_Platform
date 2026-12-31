"""What a release would deploy: the merges that changed dbt/ since the last release.

Usage: release_preview.py [commit of the last successful release]
"""

import subprocess
import sys
from pathlib import Path


def changes(released: str, repo: Path = Path(".")) -> list[str]:
    span = f"{released}..HEAD" if released else "HEAD"
    log = subprocess.run(
        ["git", "-C", str(repo), "log", "--first-parent", "-z", "--format=%s%n%b"]
        + [span, "--", "dbt"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    # A merge commit of GitHub has the pull request number in line 1 and its title below.
    return [
        ": ".join([line for line in entry.splitlines() if line][:2])
        for entry in log.split("\0")
        if entry.strip()
    ]


if __name__ == "__main__":
    print(
        "\n".join(f"- {c}" for c in changes(sys.argv[1] if len(sys.argv) > 1 else ""))
    )
