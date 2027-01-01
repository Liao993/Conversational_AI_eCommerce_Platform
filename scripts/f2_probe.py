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


I = f"{D}.order_items"
for days in (0, 1, 3, 6):
    at = f"FOR SYSTEM_TIME AS OF TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {days} DAY)" if days else ""
    q(
        f"order_items as of {days} days ago",
        f"SELECT COUNT(*) n, MAX(created_at) hi, COUNTIF(created_at < '2026-06-01') n_old, "
        f"ROUND(SUM(IF(created_at < '2026-06-01', sale_price, 0)), 2) sales_old, "
        f"BIT_XOR(FARM_FINGERPRINT(FORMAT('%d %d %d %t', id, user_id, product_id, created_at))) print FROM `{I}` {at}",
    )
    q(f"users as of {days} days ago", f"SELECT COUNT(*) n, MAX(id) hi, COUNTIF(country='China') china, BIT_XOR(FARM_FINGERPRINT(FORMAT('%d %s %s', id, email, city))) print FROM `{D}.users` {at}")
q("items per day, as of 6 days ago", f"SELECT DATE(created_at) d, COUNT(*) n FROM `{I}` FOR SYSTEM_TIME AS OF TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 6 DAY) WHERE created_at >= '2026-12-08' GROUP BY 1 ORDER BY 1")
q("orders per day now", f"SELECT DATE(created_at) d, COUNT(*) n FROM `{D}.orders` WHERE created_at >= '2026-12-15' GROUP BY 1 ORDER BY 1")
q("order status by year", f"SELECT EXTRACT(YEAR FROM created_at) y, COUNT(*) n, COUNTIF(status='Processing') processing, COUNTIF(status='Shipped') shipped, COUNTIF(status='Complete') complete, COUNTIF(status='Returned') returned, COUNTIF(status='Cancelled') cancelled FROM `{D}.orders` GROUP BY 1 ORDER BY 1")
q("orders dates", f"SELECT COUNTIF(shipped_at < created_at) ship_before, COUNTIF(delivered_at < shipped_at) deliv_before, COUNTIF(returned_at < delivered_at) ret_before, COUNTIF(num_of_item IS NULL) no_num FROM `{D}.orders`")
q("item day minus order day", f"SELECT DATE_DIFF(DATE(i.created_at), DATE(o.created_at), DAY) diff, COUNT(*) n FROM `{I}` i JOIN `{D}.orders` o USING (order_id) GROUP BY 1 ORDER BY 1")
q("keys", f"SELECT COUNTIF(p.id IS NULL) no_product, COUNTIF(v.id IS NULL) no_stock_item, COUNTIF(v.sold_at IS NULL) stock_unsold, COUNT(*) - COUNT(DISTINCT i.inventory_item_id) sold_twice FROM `{I}` i LEFT JOIN `{D}.products` p ON p.id=i.product_id LEFT JOIN `{D}.inventory_items` v ON v.id=i.inventory_item_id")
