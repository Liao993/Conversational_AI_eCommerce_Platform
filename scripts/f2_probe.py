"""Throwaway: facts about the public shop data for the F2 plan. Only totals, no rows. Not merged."""

import json
import subprocess
import urllib.request

P = "bigquery-public-data"
D = f"{P}.thelook_ecommerce"
TABLES = "distribution_centers events inventory_items order_items orders products users".split()


def run(*args):
    return subprocess.run(args, capture_output=True, text=True, check=False)


def q(name, sql):
    base = ["bq", "--project_id=conversational-ai-ecommerce", "--format=json", "--quiet", "query"]
    base += ["--use_legacy_sql=false", "--max_rows=300"]
    dry = run(*base, "--dry_run", sql)
    try:
        size = int(json.loads(dry.stdout)["statistics"]["query"]["totalBytesProcessed"])
    except Exception:
        size = -1
    r = run(*base, "--maximum_bytes_billed=1000000000", sql)
    print(f"\n## {name} ({size / 1e6:.1f} MB)")
    if r.returncode:
        print("ERROR", (r.stdout + r.stderr)[:600])
        return
    for row in json.loads(r.stdout or "[]"):
        print(json.dumps(row, ensure_ascii=False))


r = run("bq", "--format=json", "show", f"{P}:thelook_ecommerce")
d = json.loads(r.stdout) if r.returncode == 0 else {"error": r.stderr[:500]}
print({k: d.get(k) for k in ("description", "friendlyName", "labels", "location", "creationTime", "lastModifiedTime", "maxTimeTravelHours", "error")})
print("public access:", [a for a in d.get("access", []) if a.get("specialGroup") or a.get("iamMember")])

token = run("gcloud", "auth", "print-access-token").stdout.strip()
for t in TABLES:
    url = f"https://bigquery.googleapis.com/bigquery/v2/projects/{P}/datasets/thelook_ecommerce/tables/{t}:testIamPermissions"
    body = {"permissions": ["bigquery.tables.export", "bigquery.tables.getData", "bigquery.tables.createSnapshot"]}
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    try:
        print(t, json.load(urllib.request.urlopen(req, timeout=30)))
    except Exception as e:
        print(t, "ERROR", e)
    m = json.loads(run("bq", "--format=json", "show", f"{P}:thelook_ecommerce.{t}").stdout or "{}")
    print("  ", {k: m.get(k) for k in ("description", "labels", "timePartitioning", "clustering", "type")})

q("sizes", f"SELECT table_id, row_count, size_bytes, TIMESTAMP_MILLIS(creation_time) created, TIMESTAMP_MILLIS(last_modified_time) modified FROM `{D}.__TABLES__`")
q("columns", f"SELECT table_name, STRING_AGG(column_name || ' ' || data_type, ', ' ORDER BY ordinal_position) c FROM `{D}.INFORMATION_SCHEMA.COLUMNS` GROUP BY 1")
q("countries", f"SELECT country, COUNT(*) n FROM `{D}.users` GROUP BY 1 ORDER BY 2 DESC")
q("users", f"SELECT COUNT(*) n, COUNT(DISTINCT id) ids, COUNT(DISTINCT email) emails, MIN(created_at) lo, MAX(created_at) hi, MIN(age) a, MAX(age) b, COUNTIF(city IS NULL OR city='null') no_city FROM `{D}.users`")
q("orders", f"SELECT COUNT(*) n, COUNT(DISTINCT order_id) ids, MIN(created_at) lo, MAX(created_at) hi, COUNTIF(created_at > CURRENT_TIMESTAMP()) future, MAX(shipped_at) ship, MAX(delivered_at) deliv, MAX(returned_at) ret FROM `{D}.orders`")
q("order status", f"SELECT status, COUNT(*) n, ROUND(SUM(sale_price), 2) sales, COUNTIF(shipped_at < created_at) ship_before, COUNTIF(delivered_at < shipped_at) deliv_before FROM `{D}.order_items` GROUP BY 1 ORDER BY 1")
q("order_items", f"SELECT COUNT(*) n, COUNT(DISTINCT id) ids, COUNT(DISTINCT order_id) orders, MIN(created_at) lo, MAX(created_at) hi, COUNTIF(created_at > CURRENT_TIMESTAMP()) future FROM `{D}.order_items`")
q("item before user", f"SELECT COUNT(*) n, COUNTIF(o.created_at < u.created_at) before_user, COUNTIF(u.id IS NULL) orphan, COUNTIF(r.order_id IS NULL) no_order, COUNTIF(DATE(o.created_at) != DATE(r.created_at)) other_day, COUNTIF(o.status != r.status) other_status FROM `{D}.order_items` o LEFT JOIN `{D}.users` u ON u.id=o.user_id LEFT JOIN `{D}.orders` r USING (order_id)")
q("items per month", f"SELECT FORMAT_TIMESTAMP('%Y-%m', created_at) m, COUNT(*) n FROM `{D}.order_items` WHERE created_at >= '2026-06-01' GROUP BY 1 ORDER BY 1")
q("items last days", f"SELECT DATE(created_at) d, COUNT(*) n FROM `{D}.order_items` WHERE created_at >= '2026-12-20' GROUP BY 1 ORDER BY 1")
q("events", f"SELECT COUNT(*) n, COUNT(DISTINCT id) ids, MIN(created_at) lo, MAX(created_at) hi, COUNTIF(user_id IS NULL) no_user FROM `{D}.events`")
q("inventory", f"SELECT COUNT(*) n, COUNT(DISTINCT id) ids, MIN(created_at) lo, MAX(created_at) hi, COUNTIF(sold_at IS NULL) unsold FROM `{D}.inventory_items`")
q("products", f"SELECT COUNT(*) n, COUNT(DISTINCT id) ids, COUNT(DISTINCT category) cats, COUNTIF(name IS NULL) no_name, COUNTIF(brand IS NULL) no_brand FROM `{D}.products`")
# Does Google only add rows, or make the whole shop new? Compare with older versions of the table.
for days in (1, 3, 6):
    q(
        f"order_items now against {days} days ago",
        f"WITH old AS (SELECT * FROM `{D}.order_items` FOR SYSTEM_TIME AS OF TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {days} DAY)) "
        f"SELECT COUNT(o.id) old_rows, COUNT(n.id) new_rows, COUNTIF(o.id IS NULL) added, COUNTIF(n.id IS NULL) gone, "
        f"COUNTIF(o.user_id != n.user_id OR o.sale_price != n.sale_price) other_content, COUNTIF(o.status != n.status) other_status "
        f"FROM old o FULL JOIN `{D}.order_items` n USING (id)",
    )
