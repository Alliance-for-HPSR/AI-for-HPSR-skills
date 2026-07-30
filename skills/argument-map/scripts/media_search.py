#!/usr/bin/env python3
"""Free media search for argument mapping: country news (GDELT) and Bluesky.

Usage:
    python media_search.py gdelt "AI health" --country KE --days 180 --max 50 --out news.json
    python media_search.py bluesky "AI triage" --max 50 --out posts.json

GDELT DOC 2.0 covers online news worldwide, filterable by source country
(FIPS 2-letter code, e.g. KE=Kenya, SF=South Africa, IN=India, SZ=Switzerland)
and language. No key needed; hard-limited to one request per 5 seconds.
Bluesky search uses the public AppView API; no key needed.

Both endpoints may be blocked or rate-limited from shared cloud egress IPs
(HTTP 403/429). The script says so plainly when it happens — fall back to
WebFetch on the printed URL, or run from a normal machine.
"""
import argparse
import json
import sys
import time
import urllib.parse
import urllib.request

UA = "argument-map-skill/1.0 (policy research)"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def gdelt(args):
    q = f'"{args.query}"' if " " in args.query and not args.raw else args.query
    if args.country:
        q += f" sourcecountry:{args.country}"
    if args.lang:
        q += f" sourcelang:{args.lang}"
    params = {
        "query": q, "mode": "artlist", "maxrecords": str(args.max),
        "timespan": f"{args.days}d", "format": "json", "sort": "hybridrel",
    }
    url = "https://api.gdeltproject.org/api/v2/doc/doc?" + urllib.parse.urlencode(params)
    print(f"GDELT query URL (reusable with WebFetch):\n  {url}", file=sys.stderr)
    time.sleep(6)  # respect the 1-per-5s limit even across quick reruns
    try:
        body = fetch(url)
        data = json.loads(body)
    except json.JSONDecodeError:
        print("GDELT returned non-JSON (usually a rate-limit notice from a shared "
              "IP). Try again in a minute, use WebFetch on the URL above, or run "
              "from a normal machine.", file=sys.stderr)
        sys.exit(2)
    except Exception as e:
        print(f"GDELT request failed: {e}. Use WebFetch on the URL above or run "
              "from a normal machine.", file=sys.stderr)
        sys.exit(2)
    arts = [{
        "source": "gdelt", "title": a.get("title"), "url": a.get("url"),
        "outlet": a.get("domain"), "country": a.get("sourcecountry"),
        "language": a.get("language"), "date": a.get("seendate"),
    } for a in data.get("articles", [])]
    return arts


def bluesky(args):
    params = {"q": args.query, "limit": str(min(args.max, 100)), "sort": "top"}
    url = ("https://public.api.bsky.app/xrpc/app.bsky.feed.searchPosts?"
           + urllib.parse.urlencode(params))
    print(f"Bluesky query URL (reusable with WebFetch):\n  {url}", file=sys.stderr)
    try:
        data = json.loads(fetch(url))
    except Exception as e:
        print(f"Bluesky request failed: {e}. The public API often blocks "
              "datacenter IPs — use WebFetch on the URL above or run from a "
              "normal machine.", file=sys.stderr)
        sys.exit(2)
    posts = []
    for p in data.get("posts", []):
        handle = (p.get("author") or {}).get("handle", "?")
        rkey = p.get("uri", "").rsplit("/", 1)[-1]
        posts.append({
            "source": "bluesky", "author": handle,
            "text": (p.get("record") or {}).get("text", ""),
            "date": (p.get("record") or {}).get("createdAt"),
            "likes": p.get("likeCount"), "reposts": p.get("repostCount"),
            "url": f"https://bsky.app/profile/{handle}/post/{rkey}",
        })
    return posts


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gdelt", help="country-filterable online news search")
    g.add_argument("query")
    g.add_argument("--country", help="FIPS 2-letter source-country code (KE, SF, IN, BR…)")
    g.add_argument("--lang", help="source language (eng, fra, por, spa…)")
    g.add_argument("--days", type=int, default=365)
    g.add_argument("--max", type=int, default=75)
    g.add_argument("--raw", action="store_true", help="pass query unquoted (GDELT boolean syntax)")
    g.add_argument("--out")
    b = sub.add_parser("bluesky", help="Bluesky public post search")
    b.add_argument("query")
    b.add_argument("--max", type=int, default=50)
    b.add_argument("--out")
    args = ap.parse_args()

    rows = gdelt(args) if args.cmd == "gdelt" else bluesky(args)
    out = json.dumps(rows, ensure_ascii=False, indent=1)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(out)
        print(f"OK: {len(rows)} result(s) -> {args.out}")
    else:
        print(out)


if __name__ == "__main__":
    main()
