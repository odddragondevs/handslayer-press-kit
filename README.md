# Handslayer — press kit

Static press kit for **Handslayer** (Odd Dragon). Plain HTML, no build step, no
dependencies. Served by GitHub Pages.

Live: `https://congdt7.github.io/handslayer-presskit/`

## Editing

Everything is in `index.html`. Search for **`To add`** to find the gaps that
still need filling — they render as faded italics on the page.

What's left: the studio blurb under "The studio".

## ⚠️ The Discord invite expires

`discord.gg/Cp6ZRdjT3` is a **temporary** invite — it dies on **2026-08-16**.
After that the Contact section links creators into a 404.

Replace it with a permanent one: Discord → Server Settings → Invites → Edit
invite → **Expire after: Never**, **Max uses: No limit**. Then update the link
in the Contact section of `index.html`.

Check any invite before shipping it:

```sh
curl -s "https://discord.com/api/v10/invites/<code>?with_expiration=true" \
  | python3 -c "import json,sys; print(json.load(sys.stdin).get('expires_at'))"
```

`null` means it never expires — that's what you want here.

## Screenshots

**The Steam store page is the source of truth.** `img/` holds the six 1920×1080
shots Steam serves (app 4933730). The kit never invents its own images — change
the store page first, then pull the change down:

```sh
./update-screenshots.sh
```

It downloads whatever Steam currently serves, rebuilds
`handslayer-press-assets.zip`, and prints which slots changed. Run it any time;
if nothing moved it says so and downloads nothing.

**When it reports a changed slot, re-read that `<figure>` in `index.html`.** The
caption and `alt` text describe what was in the old picture. Journalists copy alt
text and screen readers read it aloud, so a stale one is a false statement about
the game, not just untidy markup.

If Steam's screenshot *count* changes, the script stops instead of guessing —
it maps Steam's ordered list onto slot names (`battle`, `shop`, …) using the
`SLOTS` line at the top, and a changed count means that order is stale. Fix
`SLOTS` and the matching `<figure>` blocks, then re-run.

`img/.steam-manifest` records the URLs of the last pull. That's how the script
knows what changed; don't hand-edit it.

### There is no key art here, and that's a gap

The kit ships screenshots only. Steam's API exposes no art bigger than
`header.jpg` (460×215) — the capsules are 231×87 and 184×69, and the page
background is 1438×810 of blurred scenery. All are too small or too generic to
hand a journalist, so none are included; `header.jpg` was pulled once and
dropped for exactly this reason. Don't re-add it.

Press want one clean key-art image — logo plus a character, no UI, ideally
≥1920px wide and also a 1200×630 crop for link previews. That has to be exported
from the game or its source art, not scraped from the store. Until then
`og:image` falls back to the battle screenshot.

## Theme

The page ships dark and follows the OS by default; the toggle at top right
overrides that and remembers the choice in `localStorage` under `theme`.

## Fonts

`fonts/` carries the same faces the game uses — Cinzel, Cinzel Decorative and
Crimson Pro — all under the SIL Open Font License.

`CrimsonPro-OFL.txt` is included. **Cinzel's OFL is still missing**: the OFL
requires the licence text to travel with the fonts, so grab `OFL.txt` from
Cinzel on Google Fonts and add it here.

## Deploying

Push to `main`. GitHub Pages redeploys on its own.

Repo → Settings → Pages → Source: `main`, folder `/ (root)`.

For a custom domain later, add a `CNAME` file containing the domain and point a
DNS record at GitHub. Pages issues the certificate free.
