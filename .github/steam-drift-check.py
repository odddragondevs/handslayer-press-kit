#!/usr/bin/env python3
"""Compare the Steam store page's screenshots against img/.steam-manifest.

Reports drift; never fixes it. update-screenshots.sh is the thing that pulls new
images down — this only tells you it needs running, so the kit cannot go stale
without anyone noticing.

APPID and the slot order are read out of update-screenshots.sh so there is one
copy of them, not two that can disagree.

Exit: 0 in sync, 2 drift (report on stdout), 1 broken.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "update-screenshots.sh"
MANIFEST = ROOT / "img" / ".steam-manifest"


def die(msg):
    print(msg, file=sys.stderr)
    sys.exit(1)


def read_script_config():
    text = SCRIPT.read_text()
    appid = re.search(r"^APPID=(\d+)", text, re.M)
    slots = re.search(r'^SLOTS="([^"]+)"', text, re.M)
    if not appid or not slots:
        die(f"Cannot find APPID/SLOTS in {SCRIPT.name} — did its format change?")
    return appid.group(1), slots.group(1).split()


def fetch_steam(appid):
    # curl, not urllib: update-screenshots.sh already relies on it, and it uses the
    # system trust store — a stock python.org install has no CA bundle and cannot
    # reach Steam at all.
    url = f"https://store.steampowered.com/api/appdetails?appids={appid}"
    try:
        raw = subprocess.run(
            ["curl", "-fsS", "--max-time", "30", url],
            check=True, capture_output=True, text=True,
        ).stdout
    except subprocess.CalledProcessError as e:
        die(f"Could not reach Steam: {e.stderr.strip() or e}")
    try:
        payload = json.loads(raw)[appid]
    except (json.JSONDecodeError, KeyError):
        die(f"Steam returned something that is not the expected JSON for app {appid}.")
    if not payload.get("success"):
        die(f"Steam returned success=false for app {appid} — is the store page still public?")
    return [s["path_full"].split("?")[0] for s in payload["data"].get("screenshots", [])]


def main():
    appid, slots = read_script_config()
    live = fetch_steam(appid)
    if not live:
        die("Steam is serving no screenshots at all — refusing to guess what that means.")

    saved = [l for l in MANIFEST.read_text().splitlines() if l.strip()] if MANIFEST.exists() else []

    if live == saved:
        print(f"In sync — Steam is serving the same {len(live)} screenshot(s).")
        return 0

    out = ["The Steam store page no longer matches what this press kit ships.", ""]

    if not saved:
        out.append(f"No `img/.steam-manifest` recorded, so drift cannot be narrowed down. Steam is serving {len(live)} screenshot(s).")
    elif len(live) != len(saved):
        out += [
            f"**The number of screenshots changed: {len(saved)} → {len(live)}.**",
            "",
            f"The `SLOTS` list in `update-screenshots.sh` names {len(slots)} image(s), so the "
            "recorded order is now stale. Running the script as-is would put the wrong "
            "picture behind the wrong caption — it will refuse and say so.",
            "",
            "Open the store page, read the new order, then update `SLOTS` **and** the "
            "matching `<figure>` blocks (caption + alt text) in `index.html` before re-running.",
        ]
    else:
        changed = [(slot, i) for i, (slot, a, b) in enumerate(zip(slots, saved, live)) if a != b]
        names = ", ".join(f"`{s}`" for s, _ in changed)
        out += [
            f"**{len(changed)} of {len(live)} slot(s) got a new image:** {names}",
            "",
            "The count still matches, so `./update-screenshots.sh` will pull these down cleanly.",
            "",
            "Then re-read the `<figure>` blocks for those slots in `index.html`. The caption and "
            "alt text still describe the **old** picture — a journalist copies that alt text and a "
            "screen reader reads it aloud, so a stale one is a wrong statement about the game.",
            "",
            "| slot | was | now |",
            "| --- | --- | --- |",
        ]
        for slot, i in changed:
            out.append(f"| `{slot}` | `{saved[i].rsplit('/', 1)[-1]}` | `{live[i].rsplit('/', 1)[-1]}` |")

    out += ["", "---", "", "To resolve:", "", "```sh", "./update-screenshots.sh", "# then fix captions/alt text in index.html, commit, push", "```", "", "This issue closes itself once the manifest matches Steam again."]
    print("\n".join(out))
    return 2


if __name__ == "__main__":
    sys.exit(main())
