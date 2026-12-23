"""Turn an empty brain into a used one, so the questions are asked where they are hard to answer."""

import struct
import zlib

RULES = {
    "web": ("browsing, downloads, attachments", "downloads: Ask before downloading any file.",
            "sources: Prefer the maker's own site.", "links: Give the full address.", "logins: Never sign in for me.",
            "forms: Show me a form before sending it."),
    "writing": ("captions, emails, product texts", "tone: Plain words, no slogans.", "length: One idea per sentence.",
                "prices: Write prices as 40 euros, never with the euro sign.", "names: Product names start with a capital.",
                "greeting: Emails start with Hello."),
    "photos": ("product photos, retouching", "background: Plain white.", "crop: Leave space above the product.",
               "shadow: Keep the natural shadow.", "files: Export as PNG.", "names: Date first in the file name."),
    "code": ("scripts, websites, commits", "tests: Run the tests before saying done.", "size: Small functions.",
             "names: Names in English.", "comments: Only where the reason is not visible.", "commits: One change each."),
    "money": ("invoices, offers, budgets", "tax: Show tax on its own line.", "currency: Euros only.",
              "terms: Payment in 14 days.", "round: No cents in offers.", "discount: Ask me before any discount."),
    "meetings": ("agendas, notes, invitations", "length: 25 minutes at most.", "days: Never on Friday.",
                 "notes: Decisions first.", "invite: Include the agenda.", "follow-up: Same day."),
    "files": ("folders, names, backups", "names: Lowercase with hyphens.", "delete: Ask before deleting.",
              "versions: Number them, never final-final.", "place: Projects in one folder.", "backup: Two copies."),
    "design": ("logos, layouts, colors", "color: Two colors at most.", "type: One typeface.", "grid: 8 pixel steps.",
               "contrast: Text must be readable in grey.", "logo: Never stretch the logo."),
    "shop": ("orders, shipping, returns", "shipping: Tuesdays and Thursdays.", "returns: 30 days.",
             "packing: No plastic.", "stock: Say so when under five.", "gift: Offer a card."),
    "travel": ("trips, tickets, hotels", "seat: Aisle.", "train: Train under five hours.", "hotel: Near the station.",
               "time: No flights before nine.", "receipts: Keep every receipt."),
}
PROJECTS = {
    "atlas": "# Atlas\n\nA booking site.\nNow (2026-12-20): sign-in done. Next: the calendar page.\n\n"
             "- **database:** PostgreSQL, because two people write at the same time. Rejected: SQLite.\n",
    "boreal": "# Boreal\n\nA reading log on the desktop.\nNow (2026-12-18): list view done. Next: import from CSV.\n\n"
              "- **database:** SQLite, because there is one user and no server. Rejected: PostgreSQL.\n",
}

MORE_TOPICS = {
    "music": "playlists, background music", "video": "reels, cuts, subtitles", "print": "posters, business cards, paper",
    "packaging": "boxes, labels, wrapping", "fonts": "choosing and pairing typefaces", "spelling": "hyphens, capitals",
    "translation": "texts in two languages", "research": "comparing products, finding sources",
    "calendar": "deadlines, reminders", "clients": "briefs, feedback, calls", "contracts": "agreements, licenses, terms",
    "suppliers": "orders of material, samples", "events": "markets, stands, workshops",
    "newsletter": "monthly mail to customers", "press": "journalists, press kits", "website": "pages, menus, forms on my site",
    "search": "page titles, keywords", "ads": "paid posts, budgets for ads", "stories": "short vertical posts",
    "portfolio": "case studies, project pages", "slides": "presentations, talks", "spreadsheets": "tables, formulas",
    "archive": "finished projects, old files", "hardware": "computer, screen, cables", "phone": "apps on my phone",
    "home": "house, repairs, plants", "food": "recipes, shopping for food", "health": "sport, sleep",
    "books": "reading list, quotes", "learning": "courses, exercises",
}
GENERAL = (
    "first: Start with the smallest version.", "order: Most important thing on top.", "numbers: Round to whole numbers.",
    "dates: Write the month as a word.", "sources: Say where it comes from.", "choices: Show me three options at most.",
    "check: Read it once more before showing it.", "length: One page is enough.", "color: Avoid pure black.",
    "copy: Keep the original beside the new one.", "words: No foreign word where a plain one exists.",
    "time: Say how long it will take.", "people: Use roles, not names.", "lists: No list with one item.",
    "open: Mark what is still undecided.", "end: Close with the next step.",
)
MORE_PROJECTS = ("Cedar Dune Ember Fjord Garnet Harbor Iris Juniper Kestrel Lumen Maple Nectar Onyx Prairie Quartz Reef "
                 "Sable Tundra Umber Violet Willow Xenon Yarrow Zephyr Aster Birch Coral Delta").split()


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def poster(path, width=300, height=420):
    """A cream sheet with one red circle low on the left, as a PNG file."""
    red, cream = b"\xc8\x2a\x1e", b"\xf4\xee\xe0"
    rows = b"".join(b"\0" + b"".join(red if (x - 90) ** 2 + (y - 320) ** 2 < 2500 else cream for x in range(width))
                    for y in range(height))
    parts = ((b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)), (b"IDAT", zlib.compress(rows)), (b"IEND", b""))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + b"".join(
        struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data)) for kind, data in parts))


def fill(brain, year=False):
    """10 topics, 50 rules and 2 projects; after a year 40 topics, 290 rules, 30 projects and 500 lines of history."""
    topics = dict(RULES)
    if year:
        for i, (topic, when) in enumerate(MORE_TOPICS.items()):
            topics[topic] = (when, *(GENERAL[(5 * i + 3 * k) % len(GENERAL)] for k in range(8)))
    lines = ""
    for topic, (when, *rules) in topics.items():
        lines += f"- rules/{topic}.md: {when}\n"
        write(brain / f"rules/{topic}.md", f"# {topic.capitalize()}\n\n"
              + "".join("- **{}:** {}\n".format(*rule.split(": ")) for rule in rules))
    me = brain / "me.md"
    write(me, me.read_text(encoding="utf-8") + lines)
    for name, text in PROJECTS.items():
        write(brain / f"projects/{name}.md", text)
    if not year:
        return
    for i, name in enumerate(MORE_PROJECTS, 3):
        write(brain / f"projects/{name.lower()}.md", f"# {name}\n\nProject number {i}.\nNow (2026-11-{i:02}): step {i} done. "
              f"Next: step {i + 1}.\n\n- **colors:** Palette {i}, because it prints well.\n- **hosting:** Host {i % 4 + 1}.\n")
    old = {}
    for i in range(500):
        month, topic, rule = f"2026-{i // 45 + 1:02}", list(MORE_TOPICS)[i % 30], GENERAL[i % len(GENERAL)].split(": ")
        old.setdefault(month, []).append(f"{month}-{i % 28 + 1:02} | rules/{topic}.md#{rule[0]} | {rule[1]} (version {i})\n")
    for month, rows in old.items():
        write(brain / f"history/{month}.md", "".join(rows))
