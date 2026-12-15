"""Refresh the profile from the public Livive catalog and GRAIL index."""
import json
from pathlib import Path
from subprocess import check_output

projects = [
    ("sm3", "SM3", "Orchestrate AI agents", "https://sm3.seekdepth.net/"),
    ("arm-rs-livive-net", "Brix", "Boot Linux on ARM", "https://arm-rs.livive.net/linux/"),
    ("mo-lab-livive-net", "ModelOps Lab", "Follow a model from training to rollback", None),
    ("rag-poc", "Northstar", "Inspect vector search results", None),
    ("tiny-rs-livive-net", "Tiny", "Compare DOS and Wasm inference", None),
    ("snow-compliance-demo", "Snowflake", "Explore contract access controls", None),
]


def fetch(url):
    return check_output(["curl", "-fsSL", "--retry", "2", "--max-time", "30", url])


livive = "https://www.livive.net/"
github = "https://github.com/jpeckenpaugh/"
catalog = {p["key"]: p for p in json.loads(fetch(livive + "projects.json"))["projects"]}
index = json.loads(fetch("https://raw.githubusercontent.com/jpeckenpaugh/grail-livive-net/main/web/data/search.json"))
reports = {entry["name"] for entry in index["entries"]}
cards = []
for repo, title, caption, override in projects:
    url = override or catalog[repo]["live_url"]
    if not override and url not in {
        "https://tiny.livive.net/", "https://rag.livive.net/",
        "https://compliance.livive.net/", "https://mo-lab.livive.net/",
    }:
        raise ValueError(url)
    folder = "previews" if repo == "tiny-rs-livive-net" else "thumbnails"
    image = fetch(f"{livive}{folder}/{repo}.webp")
    if image[8:12] != b"WEBP":
        raise ValueError(repo)
    path = Path(f"assets/{repo}.webp")
    path.write_bytes(image)
    links = f"[Source]({github}{repo})"
    if repo in reports:
        links += f" · [History]({github}grail-livive-net/blob/main/docs/repos/{repo}.md)"
    cards.append(f"[![{title}]({path})]({url})<br>**[{title}]({url})**<br>{caption}<br>{links}")

table = ["| AI & agents | Systems | Data & infrastructure |", "| --- | --- | --- |"]
for row in (cards[:3], cards[3:]):
    table.append("| " + " | ".join(row) + " |")
readme = Path("README.md")
before, rest = readme.read_text().split("<!-- showcase -->")
_, after = rest.split("<!-- /showcase -->")
readme.write_text(before + "<!-- showcase -->\n" + "\n".join(table) + "\n<!-- /showcase -->" + after)
