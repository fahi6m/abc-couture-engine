"""Real archive resolver examples for Codex chat-like commands.

No live Canva connection is assumed. Neither the repo nor the user originals
are modified when testing these commands.
"""
import pytest

from bridge.natural_language import normalize, parse_requests, resolve_requests, select_from_text
from bridge.queue import BridgeError, new_queue, read_json

DRESSES_2025 = "DAG3UN1vDCU"
DG_BIKINI_2025 = "DAG3p2lh9mE"
AP_BIKINI_2025 = "DAG3sTYCwx4"


@pytest.fixture
def registry():
    return read_json("bridge/data/archives.json")


def test_registry_has_correct_canva_verified_2025_labels(registry):
    assert len(registry["archives"]) >= 13
    assert registry["archives"][DRESSES_2025]["brand"] == "dolce_gabbana"
    assert registry["archives"][DRESSES_2025]["year"] == 2025
    assert registry["archives"][DRESSES_2025]["page_count"] == 111
    assert registry["archives"][DG_BIKINI_2025]["brand"] == "dolce_gabbana"
    assert registry["archives"][AP_BIKINI_2025]["brand"] == "agent_provocateur"


def test_dolce_2025_dress_slide_7_english(registry):
    result = resolve_requests(registry, parse_requests("Get Canva D&G 2025 Dresses Slide 7"))
    assert result["status"] == "READY_TO_SELECT"
    assert result["resolved"] == [{
        "design_id": DRESSES_2025,
        "title": "DRESSES - 2025",
        "year": 2025,
        "brand": "dolce_gabbana",
        "category": "dresses",
        "pages": [7],
    }]


def test_bengali_numerals_and_brand_alias(registry):
    result = resolve_requests(registry, parse_requests(
        "ক্যানভা থেকে ডলচে গাব্বানা ২০২৫ এর ড্রেসেসের ৭ নম্বর স্লাইডটা নাও"))
    assert result["status"] == "READY_TO_SELECT"
    assert result["resolved"][0]["design_id"] == DRESSES_2025
    assert result["resolved"][0]["pages"] == [7]


def test_bengali_number_word(registry):
    result = resolve_requests(registry, parse_requests(
        "ক্যানভা থেকে ডলসে গাব্বানা 2025 ড্রেসেস সাত নম্বর স্লাইডটা নাও"))
    assert result["status"] == "READY_TO_SELECT"
    assert result["resolved"][0]["pages"] == [7]


def test_two_brands_two_year_matched_without_cross_contamination(registry):
    q = new_queue()
    result = select_from_text(registry,q,
        "D&G 2025 Dresses Slide 7 তারপর Agent Provocateur 2025 Bikinis Slide 5")
    assert result["status"] == "SELECTIONS_RECORDED"
    assert "CANVA-DAG3UN1vDCU-P0007" in q["items"]
    assert "CANVA-DAG3sTYCwx4-P0005" in q["items"]
    assert all(i["status"] == "metadata_pending" for i in q["items"].values())
    assert all(not i["original_media_verified"] for i in q["items"].values())


def test_dg_2025_bikini_not_agent_provocateur(registry):
    result = resolve_requests(registry, parse_requests("D&G 2025 bikinis slide 5"))
    assert result["resolved"][0]["design_id"] == DG_BIKINI_2025


def test_2026_dg_dresses_and_bengali_digit(registry):
    result = resolve_requests(registry, parse_requests("Dolce & Gabbana ২০২৬ dresses slide ১২"))
    assert result["status"] == "READY_TO_SELECT"
    assert result["resolved"][0]["design_id"] == "DAHXbMwp7YM"
    assert result["resolved"][0]["pages"] == [12]


@pytest.mark.parametrize("year", [2022, 2023, 2024])
def test_missing_year_does_not_fall_back_to_2025_or_2026(registry, year):
    q = new_queue()
    result = select_from_text(registry,q,f"D&G {year} Dresses Slide 7")
    assert result["status"] == "NEEDS_CLARIFICATION"
    assert result["issues"][0]["type"] == "archive_not_indexed"
    assert not q["items"]


def test_bikini_without_brand_fails_ambiguous(registry):
    result = resolve_requests(registry, parse_requests("2025 Bikinis Slide 5"))
    assert result["status"] == "NEEDS_CLARIFICATION"
    assert result["issues"][0]["type"] == "ambiguous_archive"


def test_no_explicit_year_matching_multiple_years_is_ambiguous(registry):
    result = resolve_requests(registry, parse_requests("D&G Dresses Slide 7"))
    assert result["status"] == "NEEDS_CLARIFICATION"
    assert result["issues"][0]["type"] == "ambiguous_archive"


def test_slide_number_outside_archive(registry):
    result = resolve_requests(registry, parse_requests("D&G Dresses 2025 Slide 112"))
    assert result["status"] == "NEEDS_CLARIFICATION"
    assert result["issues"][0]["type"] == "invalid_slide_number"


def test_repeated_requests_do_not_create_duplicate_jobs(registry):
    q = new_queue()
    for _ in range(3):
        result = select_from_text(registry,q,"D&G 2025 dresses slide 7")
        assert result["status"] == "SELECTIONS_RECORDED"
    assert len(q["items"]) == 1


def test_multi_page_one_clause(registry):
    result = resolve_requests(registry, parse_requests("Agent Provocateur 2025 Bikinis Slides 5, 7 & 12"))
    assert result["status"] == "READY_TO_SELECT"
    assert result["resolved"][0]["pages"] == [5,7,12]


def test_atomic_multiple_clauses_if_one_year_is_missing(registry):
    q = new_queue()
    result = select_from_text(registry,q,"D&G 2025 Dresses Slide 7 তারপর D&G 2022 Dresses Slide 5")
    assert result["status"] == "NEEDS_CLARIFICATION"
    assert not q["items"]


def test_dry_run_never_modifies_queue(registry):
    q = new_queue()
    result = select_from_text(registry,q,"D&G 2025 Dresses Slide 7",dry_run=True)
    assert result["status"] == "PREVIEW_ONLY"
    assert result["selected"][0]["dry_run"] is True
    assert not q["items"]


def test_no_slide_number_is_a_clear_error(registry):
    with pytest.raises(BridgeError,match="Slide number"):
        parse_requests("D&G 2025 dresses")


def test_default_from_2025_margiela_knitwear_2026(registry):
    result = resolve_requests(registry,parse_requests("Maison Margiela 2026 Knitwear Slide 7"))
    assert result["resolved"][0]["design_id"] == "DAG9UrhqLVk"


def test_does_not_accept_unverified_media_export(registry):
    q = new_queue()
    result = select_from_text(registry,q,"D&G 2025 dresses slide 7")
    item = next(iter(q["items"].values()))
    assert result["media_transfer_complete"] is False
    assert item["status"] == "metadata_pending"
    assert not item["final_approved"]
