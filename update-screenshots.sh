#!/bin/sh
# Re-pull the screenshots from the Steam store page.
#
# Steam is the source of truth for this kit's images: change the store page
# first, then run this. It downloads whatever Steam currently serves, rebuilds
# the press-asset zip, and tells you what moved.
#
#   ./update-screenshots.sh
#
# The gallery in index.html names its files by what is *in* them (battle.jpg,
# shop.jpg...), but Steam only gives us an ordered list. The mapping below is
# that order, recorded by hand. If Steam's list changes, the mapping is stale —
# the script refuses to guess and tells you which slots to re-check.

set -eu

APPID=4933730
MANIFEST="img/.steam-manifest"

# Slot names, in Steam's screenshot order. Index 0 first.
SLOTS="artifacts battle character-select run-map cursed-relics boss"

cd "$(dirname "$0")"

echo "Fetching screenshot list for app $APPID..."
JSON=$(curl -fsS "https://store.steampowered.com/api/appdetails?appids=$APPID")

URLS=$(printf '%s' "$JSON" | python3 -c '
import json, sys
d = json.load(sys.stdin)["'"$APPID"'"]
if not d.get("success"):
    sys.exit("Steam returned success=false — is the app still public?")
for s in d["data"].get("screenshots", []):
    print(s["path_full"].split("?")[0])
')

[ -n "$URLS" ] || { echo "No screenshots on the store page. Nothing to do."; exit 1; }

COUNT=$(printf '%s\n' "$URLS" | wc -l | tr -d ' ')
SLOT_COUNT=$(printf '%s\n' $SLOTS | wc -l | tr -d ' ')

# Has anything actually changed since last time?
if [ -f "$MANIFEST" ] && [ "$(cat "$MANIFEST")" = "$URLS" ]; then
    echo "No change — Steam is serving the same $COUNT screenshots. Nothing downloaded."
    exit 0
fi

echo "Steam is serving $COUNT screenshot(s); this script knows $SLOT_COUNT slot name(s)."

if [ "$COUNT" -ne "$SLOT_COUNT" ]; then
    cat >&2 <<EOF

STOP — the number of screenshots changed.

The SLOTS list at the top of this script no longer matches the store page, so
downloading now would put the wrong picture behind the wrong caption. Open the
store page, look at the new order, then update SLOTS and the <figure> blocks
(caption + alt text) in index.html to match. Re-run when they agree.

EOF
    exit 1
fi

i=0
CHANGED=""
for slot in $SLOTS; do
    url=$(printf '%s\n' "$URLS" | sed -n "$((i + 1))p")
    out="img/$slot.jpg"
    old=""
    [ -f "$MANIFEST" ] && old=$(sed -n "$((i + 1))p" "$MANIFEST")

    curl -fsS -o "$out" "$url"
    if [ "$url" != "$old" ]; then
        CHANGED="$CHANGED $slot"
        echo "  updated  $out"
    else
        echo "  same     $out"
    fi
    i=$((i + 1))
done

printf '%s' "$URLS" > "$MANIFEST"

echo "Rebuilding handslayer-press-assets.zip..."
rm -f handslayer-press-assets.zip
zip -q -j handslayer-press-assets.zip img/*.jpg

if [ -n "$CHANGED" ]; then
    cat <<EOF

Done. These slots got a new image:$CHANGED

Now read the <figure> blocks for those slots in index.html. The caption and the
alt text describe what was in the *old* picture — a journalist copies that alt
text and a screen reader reads it aloud, so a stale one is a wrong statement
about your game, not just untidy markup.
EOF
else
    echo "Done. Files re-downloaded, content identical."
fi
