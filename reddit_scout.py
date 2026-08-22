"""Reddit Topic Scout — sanitized, key-free demo.

Read-only, non-commercial usage of the Reddit legacy Data API.
No secrets are stored in this repository; credentials come from environment
variables or a local (git-ignored) config.json.
"""

import argparse
import base64
import json
import os
import time
from pathlib import Path

import requests

# Reddit's required User-Agent format:
#   <platform>:<app id>:<version> (by /u/<username>)
# NEVER spoof a browser user-agent.
REDDIT_UA = "python:buildnomics-scout:1.0 (by /u/KindlyFeeling9477)"

TOKEN_URL = "https://www.reddit.com/api/v1/access_token"
API_BASE = "https://oauth.reddit.com"

# Optional local proxy (e.g. Cloudflare-protected datacenter IPs may be 403'd).
# Leave empty for direct access.
REDDIT_PROXY = os.environ.get("REDDIT_PROXY", "")


def _load_credentials():
    """Read client_id/secret from env, else from a local config.json."""
    cid = os.environ.get("REDDIT_CLIENT_ID", "")
    secret = os.environ.get("REDDIT_CLIENT_SECRET", "")
    cfg_path = Path(__file__).parent / "config.json"
    if (not cid or not secret) and cfg_path.exists():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        cid = cid or cfg.get("reddit_client_id", "")
        secret = secret or cfg.get("reddit_client_secret", "")
    return cid, secret


def get_token(client_id: str, client_secret: str) -> str:
    """OAuth2 client_credentials (application-only) token exchange."""
    auth = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
    headers = {
        "Authorization": f"Basic {auth}",
        "User-Agent": REDDIT_UA,
        "Content-Type": "application/x-www-form-urlencoded",
    }
    proxies = {"http": REDDIT_PROXY, "https": REDDIT_PROXY} if REDDIT_PROXY else None
    resp = requests.post(
        TOKEN_URL,
        headers=headers,
        data={"grant_type": "client_credentials", "scope": "read"},
        proxies=proxies,
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def _listing(subreddit: str, sort: str, limit: int, token: str) -> list[dict]:
    """Read-only fetch of public post titles from a subreddit."""
    url = f"{API_BASE}/r/{subreddit}/{sort}"
    headers = {"Authorization": f"bearer {token}", "User-Agent": REDDIT_UA}
    proxies = {"http": REDDIT_PROXY, "https": REDDIT_PROXY} if REDDIT_PROXY else None
    resp = requests.get(
        url,
        headers=headers,
        params={"limit": limit, "raw_json": 1},
        proxies=proxies,
        timeout=20,
    )
    resp.raise_for_status()
    children = resp.json().get("data", {}).get("children", [])
    return [
        {
            "title": c["data"].get("title"),
            "permalink": f"https://reddit.com{c['data'].get('permalink')}",
            "subreddit": c["data"].get("subreddit"),
        }
        for c in children
    ]


def search_subreddits(keyword: str, limit: int = 5, token: str = "") -> list[str]:
    """Dynamically discover relevant subreddits by keyword (read-only)."""
    url = f"{API_BASE}/subreddits/search"
    headers = {"Authorization": f"bearer {token}", "User-Agent": REDDIT_UA}
    proxies = {"http": REDDIT_PROXY, "https": REDDIT_PROXY} if REDDIT_PROXY else None
    resp = requests.get(
        url,
        headers=headers,
        params={"q": keyword, "limit": limit, "raw_json": 1},
        proxies=proxies,
        timeout=20,
    )
    resp.raise_for_status()
    return [c["data"]["display_name"] for c in resp.json().get("data", {}).get("children", [])]


def main():
    ap = argparse.ArgumentParser(description="Read-only Reddit topic scout (demo).")
    ap.add_argument("--subs", nargs="*", default=["technology", "business", "supplychain"])
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--sort", default="hot", choices=["hot", "top"])
    args = ap.parse_args()

    cid, secret = _load_credentials()
    if not cid or not secret:
        raise SystemExit("Set REDDIT_CLIENT_ID / REDDIT_CLIENT_SECRET (or config.json).")

    token = get_token(cid, secret)
    for sub in args.subs:
        posts = _listing(sub, args.sort, args.limit, token)
        print(f"\n=== r/{sub} ({args.sort}) — {len(posts)} posts ===")
        for p in posts:
            print(f" - {p['title']}")
        time.sleep(1)  # be polite; stay well under rate limits


if __name__ == "__main__":
    main()
