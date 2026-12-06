
from crawler import check_broken_links


def analyze_seo(page_data):

    results = {}

    # 1. Title analysis
    title = page_data.get("title", "")
    title_length = len(title)

    results["title"] = {
        "value": title,
        "length": title_length,
        "status": "PASS" if 30 <= title_length <= 60 else "FAIL"
    }

    # 2. Meta description analysis
    meta = page_data.get("meta_description", "")
    meta_length = len(meta)

    results["meta_description"] = {
        "value": meta,
        "length": meta_length,
        "status": "PASS" if 70 <= meta_length <= 160 else "FAIL"
    }

    # 3. Broken internal links
    links = page_data.get("internal_links", [])
    link_results = check_broken_links(links)

    links_fully_checked = (
        link_results["checked_links"] == len(set(links))
    )

    results["internal_links"] = {
        "total_links": len(links),
        "checked_links": link_results["checked_links"],
        "broken_count": link_results["broken_count"],
        "broken_links": link_results["broken_links"],
        "status": (
            "PASS"
            if links_fully_checked and link_results["broken_count"] == 0
            else "FAIL"
        )
    }

    # 4. Image alt text
    images = page_data.get("images", [])

    images_with_alt = sum(
        1 for image in images
        if image.get("alt", "").strip()
    )

    image_percentage = (
        round(images_with_alt / len(images) * 100, 2)
        if images else 0
    )

    results["image_alt_text"] = {
        "total_images": len(images),
        "images_with_alt": images_with_alt,
        "coverage_percentage": image_percentage,
        "status": "PASS" if images and image_percentage >= 90 else "FAIL"
    }

    # 5. Heading structure
    headings = page_data.get("h1_headings", [])
    h1_count = len(headings)

    results["heading_structure"] = {
        "h1_count": h1_count,
        "has_h1": h1_count > 0,
        "status": "PASS" if h1_count == 1 else "FAIL"
    }

    return results


def calculate_seo_score(results):

    weights = {
        "title": 25,
        "meta_description": 25,
        "internal_links": 25,
        "image_alt_text": 15,
        "heading_structure": 10
    }

    score = 0

    for metric, weight in weights.items():

        if results.get(metric, {}).get("status") == "PASS":
            score += weight

    return {
        "score": score,
        "maximum_score": 100,
        "percentage": score,
        "grade": (
            "Excellent" if score >= 90
            else "Good" if score >= 75
            else "Needs Improvement" if score >= 50
            else "Poor"
        )
    }
