"""Safe natural-language Canva reference selection for the ABC Couture Engine.

Supported: Bengali/English garment categories, brand aliases, collection year,
one or more slide numbers, and multi-clause requests. Does not access Canva;
only resolves previously verified records in the persistent GitHub registry.
Never silently falls back to a different year or garment category.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from .queue import BridgeError, add_selection

BENGALI_NUMERALS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
ARABIC_NUMERALS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

BRANDS = {
    "dolce_gabbana": (
        r"\bd\s*&\s*g\b", r"\bdg\b", r"\bdolce\s*(?:&|and)?\s*gabbana\b",
        r"ডলচে", r"ডলসে", r"গাব্বানা", r"গাবানা", r"ডি\s*এন্ড\s*জি",
    ),
    "agent_provocateur": (
        r"\bagent\s+provocateur\b", r"\bap\b", r"এজেন্ট", r"প্রভোকা", r"এপি",
    ),
    "maison_margiela": (r"\bmaison\s+margiela\b", r"\bmargiela\b", r"মার্জিয়েলা", r"মার্জিলা"),
    "valentino": (r"\bvalentino\b", r"ভ্যালেন্টিনো"),
}

CATEGORIES = {
    "dresses": (r"\bdress(?:es)?\b", r"ড্রেস"),
    "bikinis": (r"\bbikinis?\b", r"বিকিনি"),
    "lingerie_bras": (r"\bbras?\b", r"ব্রা"),
    "knitwear": (r"\bknitwear\b", r"নিটওয়্যার", r"নিটওয়ার", r"নিটওয়ার", r"নিটওয়ার", r"সোয়েটার", r"\bcardigans?\b"),
    "shirts_tops": (r"\bshirts?\b", r"\btops?\b", r"\bt-shirts?\b", r"শার্ট", r"টপস", r"টি-শার্ট"),
    "lingerie": (r"\blingerie\b", r"লিঞ্জেরি", r"লিঙ্গেরি"),
    "swimwear": (r"\bswimwear\b", r"\bswimsuits?\b", r"সুইমওয়্যার", r"সুইমস্যুট"),
    "skirts": (r"\bskirts?\b", r"স্কার্ট"),
    "nightwear": (r"\bnightwear\b", r"নাইটওয়্যার"),
    "corsets": (r"\bcorsets?\b", r"\bbasques?\b", r"কর্সেট"),
    "underwear": (r"\bunderwear\b", r"আন্ডারওয়্যার"),
    "clothing": (r"\bclothing\b", r"ক্লোদিং"),
    "pants_shorts": (r"\bpants?\b", r"\bshorts?\b", r"প্যান্ট", r"শর্টস"),
    "eveningwear": (r"\bevening\b", r"\bcocktail\b", r"ইভনিং", r"ককটেল"),
    "sweaters_cardigans": (r"\bsweaters?\b", r"\bcardigans?\b", r"সোয়েটার", r"কার্ডিগান"),
}

# Short spoken numerals are recognized only immediately before a slide marker.
NUMBER_WORDS = {
    "এক": 1, "দুই": 2, "তিন": 3, "চার": 4, "পাঁচ": 5,
    "ছয়": 6, "ছয়": 6, "সাত": 7, "আট": 8, "নয়": 9, "নয়": 9, "দশ": 10,
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}

SLIDE_AFTER = re.compile(
    r"(?:slides?|pages?|স্লাইড|পেজ|পৃষ্ঠা)\s*"
    r"(?:number|no\.?|নম্বর|নাম্বার|নং|#)?\s*[:#-]?\s*"
    r"(\d{1,3}(?:\s*[,/&]\s*\d{1,3})*)", re.I
)
SLIDE_BEFORE = re.compile(
    r"(\d{1,3})\s*(?:(?:নম্বর|নাম্বার|নং|number|no\.?)\s*)?"
    r"(?:স্লাইড|slides?|পেজ|pages?)", re.I
)
CLAUSE_SEPARATORS = re.compile(
    r"\s*(?:;|\n|তারপর|তারপরে|এরপর|এবং|তার\s+পর|\bthen\b|\balso\b)\s*", re.I
)
DESIGN_ID = re.compile(r"\bD[A-Za-z0-9_-]{10}\b")


@dataclass(frozen=True)
class Request:
    brand: str | None
    year: int | None
    category: str | None
    pages: tuple[int, ...]
    design_id: str | None
    raw: str


def normalize(text: str) -> str:
    if not isinstance(text, str) or not text.strip():
        raise BridgeError("A natural-language request is required")
    normalized = unicodedata.normalize("NFKC", text).translate(BENGALI_NUMERALS).translate(ARABIC_NUMERALS)
    for word, number in NUMBER_WORDS.items():
        # Replace only in a slide-number context, preserving garment names.
        normalized = re.sub(
            re.escape(word) + r"\s+(?=(?:নম্বর|নাম্বার|নং|স্লাইড|slide)\b?)",
            str(number) + " ", normalized, flags=re.I
        ) if False else normalized
        # Bengali word boundaries do not reliably match script-adjacent suffixes.
        normalized = re.sub(
            r"(?<![\w])" + re.escape(word) +
            r"(?=\s+(?:নম্বর|নাম্বার|নং|স্লাইড|slide))",
            str(number), normalized, flags=re.I
        )
    return normalized.lower()


def _detect_alias(text: str, aliases: dict[str, tuple[str, ...]]) -> str | None:
    found = {name for name, patterns in aliases.items()
             if any(re.search(pattern, text, re.I) for pattern in patterns)}
    if len(found) > 1:
        # Some synonyms intentionally overlap (e.g. knitwear & cardigans);
        # category logic below handles the known specific/general overlap.
        if aliases is CATEGORIES and found == {"knitwear", "sweaters_cardigans"}:
            return "knitwear"
        raise BridgeError("Several garment categories or brands detected in one clause; separate them")
    return next(iter(found)) if found else None


def _page_numbers(clause: str) -> tuple[int, ...]:
    found = []
    for match in SLIDE_AFTER.finditer(clause):
        found.extend(int(x) for x in re.findall(r"\d{1,3}", match.group(1)))
    for match in SLIDE_BEFORE.finditer(clause):
        found.append(int(match.group(1)))
    # Do not conflate collection year with page number.
    return tuple(dict.fromkeys(found))


def parse_requests(text: str) -> list[Request]:
    source = normalize(text)
    clauses = [c.strip(" ,،.।-") for c in CLAUSE_SEPARATORS.split(source) if c.strip(" ,،.।-")]
    results = []
    last_brand = None
    last_category = None
    last_year = None
    for clause in clauses:
        brand = _detect_alias(clause, BRANDS) or last_brand
        category = _detect_alias(clause, CATEGORIES) or last_category
        years = {int(x) for x in re.findall(r"(?<!\d)20(?:2\d|3\d)(?!\d)", clause)}
        if len(years) > 1:
            raise BridgeError("Specify one collection year per clause")
        year = next(iter(years)) if years else last_year
        pages = _page_numbers(clause)
        design = DESIGN_ID.search(clause)
        if not pages:
            raise BridgeError("Slide number not found: " + clause[:120])
        results.append(Request(brand, year, category, pages,
                               design.group(0) if design else None, clause))
        last_brand, last_category, last_year = brand, category, year
    if not results:
        raise BridgeError("No slide request found")
    return results


def _archive_match(record: dict, request: Request) -> bool:
    if request.design_id:
        return record.get("design_id") == request.design_id
    if request.brand and record.get("brand") != request.brand:
        return False
    if request.year and record.get("year") != request.year:
        return False
    if request.category and record.get("category") != request.category:
        return False
    return True


def resolve_requests(registry: dict, requests: list[Request]) -> dict:
    archives = registry.get("archives", {})
    resolved = []
    issues = []
    for request in requests:
        if not request.brand and not request.design_id and not request.category:
            issues.append({"type": "missing_archive_identity", "request": request.raw})
            continue
        matches = [a for a in archives.values() if _archive_match(a, request)]
        if len(matches) > 1:
            preferred = [m for m in matches if m.get("preferred") is True]
            if len(preferred) == 1 and request.brand and request.category and request.year:
                matches = preferred
        if len(matches) == 0:
            related = [a for a in archives.values()
                       if request.category and a.get("category") == request.category
                       and (not request.brand or a.get("brand") == request.brand)]
            issues.append({"type": "archive_not_indexed", "request": request.raw,
                           "requested_brand": request.brand, "requested_year": request.year,
                           "requested_category": request.category,
                           "related": [{"title": a["title"], "year": a.get("year"),
                                        "design_id": a["design_id"]} for a in related[:8]]})
            continue
        if len(matches) > 1:
            issues.append({"type": "ambiguous_archive", "request": request.raw,
                           "options": [{"design_id": a["design_id"], "title": a["title"],
                                        "year": a.get("year"), "brand": a.get("brand"),
                                        "pages": a["page_count"]} for a in matches]})
            continue
        archive = matches[0]
        invalid = [page for page in request.pages if not 1 <= page <= archive["page_count"]]
        if invalid:
            issues.append({"type": "invalid_slide_number", "request": request.raw,
                           "invalid": invalid, "page_count": archive["page_count"]})
            continue
        resolved.append({"design_id": archive["design_id"], "title": archive["title"],
                         "year": archive.get("year"), "brand": archive.get("brand"),
                         "category": archive["category"], "pages": list(request.pages)})
    return {"status": "READY_TO_SELECT" if not issues else "NEEDS_CLARIFICATION",
            "resolved": resolved, "issues": issues}


def select_from_text(registry: dict, queue: dict, text: str, *, dry_run: bool = False) -> dict:
    resolution = resolve_requests(registry, parse_requests(text))
    if resolution["issues"]:
        # Atomic: no partial selection or guessing if any clause is ambiguous.
        return resolution
    selected = []
    for item in resolution["resolved"]:
        for page in item["pages"]:
            if dry_run:
                selected.append({"selection_id": f"CANVA-{item['design_id']}-P{page:04d}",
                                 "dry_run": True})
            else:
                selected.append(add_selection(registry, queue,
                                              design_id=item["design_id"],
                                              page_number=page))
    return {"status": "PREVIEW_ONLY" if dry_run else "SELECTIONS_RECORDED",
            "resolved": resolution["resolved"], "selected": selected,
            "media_transfer_complete": False,
            "notes": "Codex can select existing archive IDs offline; raw Canva source images are not imported by this operation."}
