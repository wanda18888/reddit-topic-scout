# Reddit Topic Scout (public, sanitized demo)

This is a **read-only, non-commercial** content-research helper that uses the
Reddit **legacy Data API** (`oauth.reddit.com`) to fetch public post titles from
a small set of subreddits, as source material for YouTube video topic research.

## What it does

- Authenticates via **OAuth2 client_credentials** (application-only) using a
  registered Reddit app.
- Performs **read-only** `GET` requests to:
  - `/r/{subreddit}/hot` and `/r/{subreddit}/top` (public post titles + permalinks)
  - subreddit search (to dynamically discover relevant communities)
- Runs **locally** a few times per week, at **well under 100 requests/minute**.
- **Does not** post, comment, vote, send messages, collect user profiles, or
  perform any moderation action.
- Retains only post titles + permalinks as a transient idea list on the local
  machine; deleted content is not retained.

## Compliance

- Honest `User-Agent`: `python:buildnomics-scout:1.0 (by /u/KindlyFeeling9477)`
- Complies with Reddit's Responsible Builder Policy, Developer Terms, and Data
  API Terms.
- No User Content is used to train machine-learning models; the API output is
  only used as human-facing topic inspiration.

## Setup

```bash
pip install requests
export REDDIT_CLIENT_ID="your_client_id"
export REDDIT_CLIENT_SECRET="your_client_secret"
python reddit_scout.py --subs technology business supplychain
```

Or copy `config.example.json` to `config.json` and fill in the two empty fields.

## Note

This repository deliberately contains **no secrets**. The real deployment reads
credentials from environment variables / a local (git-ignored) `config.json`.
