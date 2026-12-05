"""Rewrites the review block of the profile README from the public feed of shedux.dev."""
import json, pathlib, re, urllib.request

FEED = "https://shedux.dev/vouches.json"
README = pathlib.Path("profile/README.md")
START, END = "<!-- reviews:start -->", "<!-- reviews:end -->"


def clean(value):
    # Review text comes from visitors: no HTML and no GitHub mentions.
    return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("@", "&#64;")


def block(reviews):
    parts = []
    for r in reviews:
        stars = "★" * r["rating"] + "☆" * (5 - r["rating"])
        quote = "\n".join("> " + clean(line) for line in r["review"].strip().splitlines())
        job = ", ".join(clean(x) for x in (r.get("title"), r["service"]) if x)
        parts.append(f"{stars}\n{quote}\n\n**{clean(r['name'])}**, {job} ([review](https://shedux.dev/reviews/{int(r['id'])}))")
    return "\n\n".join(parts + ["[All reviews](https://shedux.dev/reviews)"])


request = urllib.request.Request(FEED, headers={"User-Agent": "sheduxdevworks-profile"})
with urllib.request.urlopen(request, timeout=30) as response:
    reviews = json.load(response)
# An empty feed means the database was away, so the old block stays.
if reviews:
    text = README.read_text(encoding="utf-8")
    new, found = re.subn(re.escape(START) + ".*?" + re.escape(END), lambda _: START + "\n" + block(reviews) + "\n" + END, text, flags=re.S)
    if found != 1:
        raise SystemExit("review markers are missing")
    README.write_text(new, encoding="utf-8")
