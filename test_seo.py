
import pytest
import sys
from pathlib import Path
from unittest.mock import patch

# Add the app folder to Python's import path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from seo_analyzer import analyze_seo, calculate_seo_score


# Sample page data for testing
@pytest.fixture
def sample_page():
    return {
        "title": "Complete Guide to Digital Marketing Strategies",
        "meta_description": (
            "Discover effective digital marketing strategies to grow "
            "your business and reach more customers online."
        ),
        "internal_links": ["/about", "/contact"],
        "images": [
            {"src": "image1.jpg", "alt": "Marketing dashboard"},
            {"src": "image2.jpg", "alt": "SEO analysis"},
        ],
        "h1_headings": ["Digital Marketing Guide"]
    }


# Test 1: Valid SEO data should pass the title check
@patch("seo_analyzer.check_broken_links")
def test_title_pass(mock_links, sample_page):
    mock_links.return_value = {
        "checked_links": 2,
        "broken_count": 0,
        "broken_links": []
    }

    results = analyze_seo(sample_page)

    assert results["title"]["status"] == "PASS"
    assert results["title"]["length"] >= 30


# Test 2: Short title should fail
@patch("seo_analyzer.check_broken_links")
def test_short_title_fail(mock_links, sample_page):
    mock_links.return_value = {
        "checked_links": 2,
        "broken_count": 0,
        "broken_links": []
    }

    sample_page["title"] = "SEO Guide"

    results = analyze_seo(sample_page)

    assert results["title"]["status"] == "FAIL"


# Test 3: Valid meta description should pass
@patch("seo_analyzer.check_broken_links")
def test_meta_description_pass(mock_links, sample_page):
    mock_links.return_value = {
        "checked_links": 2,
        "broken_count": 0,
        "broken_links": []
    }

    results = analyze_seo(sample_page)

    assert results["meta_description"]["status"] == "PASS"


# Test 4: Broken internal links should fail
@patch("seo_analyzer.check_broken_links")
def test_broken_internal_links_fail(mock_links, sample_page):
    mock_links.return_value = {
        "checked_links": 2,
        "broken_count": 1,
        "broken_links": ["/contact"]
    }

    results = analyze_seo(sample_page)

    assert results["internal_links"]["status"] == "FAIL"
    assert results["internal_links"]["broken_count"] == 1


# Test 5: Images without alt text should fail
@patch("seo_analyzer.check_broken_links")
def test_missing_image_alt_text(mock_links, sample_page):
    mock_links.return_value = {
        "checked_links": 2,
        "broken_count": 0,
        "broken_links": []
    }

    sample_page["images"] = [
        {"src": "image1.jpg", "alt": ""},
        {"src": "image2.jpg", "alt": ""}
    ]

    results = analyze_seo(sample_page)

    assert results["image_alt_text"]["status"] == "FAIL"
    assert results["image_alt_text"]["coverage_percentage"] == 0


# Test 6: Exactly one H1 heading should pass
@patch("seo_analyzer.check_broken_links")
def test_heading_structure_pass(mock_links, sample_page):
    mock_links.return_value = {
        "checked_links": 2,
        "broken_count": 0,
        "broken_links": []
    }

    results = analyze_seo(sample_page)

    assert results["heading_structure"]["status"] == "PASS"
    assert results["heading_structure"]["h1_count"] == 1


# Test 7: Empty page data should not crash
@patch("seo_analyzer.check_broken_links")
def test_empty_page_data(mock_links):
    mock_links.return_value = {
        "checked_links": 0,
        "broken_count": 0,
        "broken_links": []
    }

    results = analyze_seo({})

    assert results["title"]["status"] == "FAIL"
    assert results["meta_description"]["status"] == "FAIL"
    assert results["heading_structure"]["status"] == "FAIL"


# Test 8: SEO score calculation
def test_calculate_seo_score():
    results = {
        "title": {"status": "PASS"},
        "meta_description": {"status": "PASS"},
        "internal_links": {"status": "PASS"},
        "image_alt_text": {"status": "FAIL"},
        "heading_structure": {"status": "PASS"}
    }

    score = calculate_seo_score(results)

    assert score["score"] == 85
    assert score["maximum_score"] == 100
    assert score["grade"] == "Good"
