#!/usr/bin/env python3
"""The words of iPhone version 1.0.6: numbers tapped anywhere open in the app (InternationalCall/DefaultCalling.swift).

  tapped_number.py <version id>            prints what each App Store language would get
  tapped_number.py <version id> --write    writes "What's New" and one line in the description, and the reviewers' note

The sentence is tapped-number.json, the same one Google Play shows since 1.0.5. A language without one (Indian languages
Apple added) keeps its description and says it in English under "What's New". The line goes after the description's first
paragraph, with the iOS version it needs; a description that has it already is left alone.
"""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from listing import REVIEW_NOTES, asc  # noqa: E402

LINES = json.load(open(os.path.join(HERE, "tapped-number.json")))
NEEDS = " (iOS 18.3+)"
# Since 24 Dec 2026 (listing.py US_FIRST). Said in the two languages people inside the US read; Apple copies the last
# version's descriptions into a new one, and those were written before.
FROM_US = {"en": "Calls can’t be made from inside the United States. Calling US numbers from any other country works.",
           "es": "No se puede llamar desde dentro de Estados Unidos. Llamar a números de Estados Unidos desde cualquier otro país sí funciona."}
REVIEW = """

10. New in 1.0.6: the app can be the iPhone's default calling app. To check (iOS 18.3 or later): Settings > Apps > Default Apps > Calling > InternationalCall, then tap a phone number on a web page: it opens in the Call tab with its price, and nothing is called until the person taps Call. "Call it with your phone instead" hands it back to the iPhone (Apple's telephony: link). The app places calls and does not receive them: the "voip" background mode is there because Apple requires it of a default calling app, and CallKit tells us that the iPhone is on another call."""


def notes_for() -> str:
    """The whole note as listing.py keeps it, with this version's point: Apple copies the last version's into a new one,
    and that one does not say yet that nobody can call from inside the US."""
    return REVIEW_NOTES + REVIEW


def line(locale: str):
    alias = {"zh-Hans": "zh-Hans", "zh-Hant": "zh-Hant", "pt-BR": "pt-BR", "pt-PT": "pt-PT"}.get(locale, locale.split("-")[0])
    return LINES.get(alias)


def change(loc: dict) -> tuple:
    a = loc["attributes"]
    said, text = line(a["locale"]), a.get("description") or ""
    new = {"whatsNew": said or LINES["en"]}
    if said and said not in text:
        first, rest = (text.split("\n", 1) + [""])[:2]
        full = f"{first}\n\n{said}{NEEDS}\n{rest}" if rest else f"{first}\n\n{said}{NEEDS}"
        if len(full) <= 4000:
            new["description"] = text = full
    place = FROM_US.get(a["locale"].split("-")[0])
    if place and place not in text and "salvo Estados Unidos" not in text:
        first, rest = (text.split("\n", 1) + [""])[:2]
        full = f"{first}\n\n{place}\n{rest}"
        if len(full) > 4000:
            sys.exit(f"{a['locale']}: no room for the line about calls from inside the US, shorten the description")
        new["description"] = full
    return loc["id"], a["locale"], new


if __name__ == "__main__":
    version = sys.argv[1]
    todo = [change(l) for l in asc("GET", f"/v1/appStoreVersions/{version}/appStoreVersionLocalizations?limit=200")["data"]]
    print(len(todo), "languages;", sum("description" in n for _, _, n in todo), "get the line in the description; What's New in English:",
          " ".join(l for _, l, _ in todo if not line(l)) or "none")
    if "--write" not in sys.argv:
        print("reviewers' note:", len(notes_for()), "of 4000 characters")
        print(next(n for _, l, n in todo if l == "en-US")["description"][:700])
        sys.exit()
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda t: asc("PATCH", f"/v1/appStoreVersionLocalizations/{t[0]}", {"data": {
            "type": "appStoreVersionLocalizations", "id": t[0], "attributes": t[2]}}), todo))
    detail = asc("GET", f"/v1/appStoreVersions/{version}/appStoreReviewDetail")["data"]
    notes = detail["attributes"]["notes"]
    if "New in 1.0.6" not in notes:
        room = notes_for()
        if len(room) > 4000:
            sys.exit(f"the reviewers' note would be {len(room)} characters, Apple takes 4000: shorten it first")
        asc("PATCH", f"/v1/appStoreReviewDetails/{detail['id']}", {"data": {"type": "appStoreReviewDetails", "id": detail["id"], "attributes": {"notes": room}}})
    print("written")
