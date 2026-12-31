"""Step 11, run in GitHub Actions as sa-dev: the sign-in works and the limits hold.

Google must refuse writing prod, signing in as sa-prod and large queries. The last one is "the broken moment": what a
query would read and cost without the limits.
"""

import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

PROJECT = "conversational-ai-ecommerce"
CAP_BYTES = 1_000_000_000
# The cap is proven on a small table with a tiny cap: the daily quota can't refuse this one.
TINY_CAP_BYTES = 10 * 1024 * 1024
SMALL_QUERY = "SELECT * FROM `bigquery-public-data.thelook_ecommerce.events`"
# A very large public table: far above the cap and above the daily quota.
BIG_QUERY = "SELECT content FROM `bigquery-public-data.github_repos.contents`"
USD_PER_TIB, FREE_TIB = 6.25, 1


def cost_usd(bytes_read: int) -> tuple[float, float]:
    """On-demand price of one run, and of a daily job for 30 days, in a fresh month."""
    tib = bytes_read / 2**40
    return tuple(max(0, tib * runs - FREE_TIB) * USD_PER_TIB for runs in (1, 30))


def expect_refused(what: str, code: int, output: str, *reasons: str) -> None:
    if code == 0:
        sys.exit(f"FAILED: {what} was allowed. It must be refused.")
    flat = " ".join(output.split())  # bq wraps long errors over several lines
    if not any(reason in flat for reason in reasons):
        sys.exit(f"FAILED: {what} failed, but not with any of {reasons}:\n{output}")
    print(f"Refused as expected: {what}\n{output.strip()}\n")


def bq_query(
    sql: str, *, dry_run: bool = False, cap: int = CAP_BYTES
) -> subprocess.CompletedProcess:
    """Every query that runs has the byte cap. A dry run is free and reads nothing."""
    limit = "--dry_run" if dry_run else f"--maximum_bytes_billed={cap}"
    return subprocess.run(
        ["bq", f"--project_id={PROJECT}", "--format=json", "--quiet", "query"]
        + ["--use_legacy_sql=false", limit, sql],
        capture_output=True,
        text=True,
        check=False,
    )


def must_work(sql: str, **options: bool) -> str:
    result = bq_query(sql, **options)
    if result.returncode != 0:
        sys.exit(f"FAILED: {sql}\n{result.stdout}{result.stderr}")
    return result.stdout


def post(url: str, body: dict, token: str = "") -> tuple[int, str]:
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, json.dumps(body).encode(), headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return 0, response.read().decode()
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode()


def google_token(project_number: str) -> str:
    """Exchange this job's GitHub token for a Google token, as the auth action does."""
    provider = (
        f"iam.googleapis.com/projects/{project_number}/locations/global/"
        "workloadIdentityPools/github/providers/github"
    )
    request = urllib.request.Request(
        os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"]
        + "&audience="
        + urllib.parse.quote(f"https://{provider}", safe=""),
        headers={
            "Authorization": f"bearer {os.environ['ACTIONS_ID_TOKEN_REQUEST_TOKEN']}"
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        github_token = json.load(response)["value"]
    code, body = post(
        "https://sts.googleapis.com/v1/token",
        {
            "grantType": "urn:ietf:params:oauth:grant-type:token-exchange",
            "audience": f"//{provider}",
            "scope": "https://www.googleapis.com/auth/cloud-platform",
            "requestedTokenType": "urn:ietf:params:oauth:token-type:access_token",
            "subjectToken": github_token,
            "subjectTokenType": "urn:ietf:params:oauth:token-type:jwt",
        },
    )
    if code != 0:
        sys.exit(f"FAILED: Google refused the GitHub token: {code} {body}")
    return json.loads(body)["access_token"]


def sign_in_as(account: str, token: str) -> tuple[int, str]:
    code, body = post(
        "https://iamcredentials.googleapis.com/v1/projects/-/serviceAccounts/"
        f"{account}@{PROJECT}.iam.gserviceaccount.com:generateAccessToken",
        {"scope": ["https://www.googleapis.com/auth/cloud-platform"]},
        token,
    )
    return code, "" if code == 0 else body  # never print a token


def report(text: str) -> None:
    print(text)
    with open(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull), "a") as summary:
        summary.write(text + "\n")


def main() -> None:
    table = f"analytics_dev.zz_check_{os.environ['GITHUB_RUN_ID']}"
    must_work(f"CREATE TABLE {table} (x INT64)")
    must_work(f"DROP TABLE {table}")
    report("Signed in without a key, and created and removed a test table in dev.")

    prod = f"analytics_prod.zz_check_{os.environ['GITHUB_RUN_ID']}"
    result = bq_query(f"CREATE TABLE {prod} (x INT64)")
    if result.returncode == 0:
        bq_query(f"DROP TABLE {prod}")  # do not leave the proof of the hole behind
    expect_refused(
        "writing to prod as sa-dev",
        result.returncode,
        result.stdout + result.stderr,
        "Access Denied",
    )

    token = google_token(os.environ["PROJECT_NUMBER"])
    # The control: the same method works for sa-dev, so a refusal of sa-prod means something.
    code, body = sign_in_as("sa-dev", token)
    if code != 0:
        sys.exit(f"FAILED: signing in as sa-dev: {code} {body}")
    code, body = sign_in_as("sa-prod", token)
    expect_refused("signing in as sa-prod from here", code, body, "PERMISSION_DENIED")

    result = bq_query(SMALL_QUERY, cap=TINY_CAP_BYTES)
    expect_refused(
        "a query over its byte cap",
        result.returncode,
        result.stdout + result.stderr,
        "bytes billed",
    )

    dry = json.loads(must_work(BIG_QUERY, dry_run=True))
    size = int(dry["statistics"]["query"]["totalBytesProcessed"])
    result = bq_query(BIG_QUERY)
    # Which of the two limits Google checks first is not documented. Both are a stop.
    error = result.stdout + result.stderr
    expect_refused(
        "a very large query", result.returncode, error, "bytes billed", "uota"
    )
    one, month = cost_usd(size)
    report(
        f"Query over the cap: `{BIG_QUERY}` would read {size / 2**40:.2f} TiB. "
        f"Refused: {' '.join(error.split())} Without the limits: USD {one:.2f} for one run, "
        f"USD {month:.2f} as a daily job for 30 days (USD {USD_PER_TIB} per TiB after the free "
        f"{FREE_TIB} TiB)."
    )


if __name__ == "__main__":
    main()
