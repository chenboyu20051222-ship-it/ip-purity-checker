#!/usr/bin/env python3
"""Check whether IP addresses look like residential, proxy, or hosting exits.

Uses the public ip-api.com batch endpoint. No API key required for
non-commercial use; please respect the provider's rate limits.

Usage:
    python3 ip_purity.py 8.8.8.8 1.1.1.1
    python3 ip_purity.py --json 8.8.8.8
    echo 8.8.8.8 | python3 ip_purity.py -
"""

import argparse
import json
import sys
import urllib.request

API_URL = "http://ip-api.com/batch?fields=status,message,query,country,city,isp,org,as,proxy,hosting,mobile"
BATCH_SIZE = 100


def classify(entry):
    """Return a short verdict for one ip-api result dict."""
    if entry.get("status") != "success":
        return "unknown"
    if entry.get("hosting"):
        return "hosting"
    if entry.get("proxy"):
        return "proxy-flagged"
    if entry.get("mobile"):
        return "mobile"
    return "clean"


def lookup(ips, opener=urllib.request.urlopen):
    """Look up a list of IPs and return a list of result dicts."""
    results = []
    for start in range(0, len(ips), BATCH_SIZE):
        chunk = ips[start:start + BATCH_SIZE]
        body = json.dumps([{"query": ip} for ip in chunk]).encode()
        request = urllib.request.Request(
            API_URL, data=body, headers={"Content-Type": "application/json"}
        )
        with opener(request, timeout=15) as response:
            results.extend(json.loads(response.read().decode()))
    for entry in results:
        entry["verdict"] = classify(entry)
    return results


def format_table(results):
    lines = []
    for e in results:
        if e.get("status") != "success":
            lines.append(f"{e.get('query', '?'):>15}  unknown  ({e.get('message', 'lookup failed')})")
            continue
        place = ", ".join(p for p in (e.get("city"), e.get("country")) if p)
        lines.append(
            f"{e['query']:>15}  {e['verdict']:<13} {place}  {e.get('isp', '')}  {e.get('as', '')}"
        )
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("ips", nargs="+", help="IP addresses, or - to read from stdin")
    parser.add_argument("--json", action="store_true", help="output JSON instead of a table")
    args = parser.parse_args(argv)

    ips = []
    for item in args.ips:
        if item == "-":
            ips.extend(line.strip() for line in sys.stdin if line.strip())
        else:
            ips.append(item)
    if not ips:
        parser.error("no IP addresses given")

    results = lookup(ips)
    print(json.dumps(results, indent=2, ensure_ascii=False) if args.json else format_table(results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
