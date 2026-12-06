
from crawler import fetch_page
from seo_analyzer import analyze_seo, calculate_seo_score
from ai_recommendations import generate_recommendations


def run_audit(website_url):

    print("\nStarting SEO Audit...")
    print("Website:", website_url)

    # Step 1: Crawl website
    page_data = fetch_page(website_url)

    if "error" in page_data:
        print("Crawling failed:", page_data["error"])
        return

    # Step 2: Analyze SEO
    seo_results = analyze_seo(page_data)
        # Calculate overall SEO score
    score_results = calculate_seo_score(seo_results)
        # Generate AI recommendations
    recommendations = generate_recommendations(seo_results)

    print("\n========== AI MARKETING RECOMMENDATIONS ==========")
    print(recommendations)

    print("\n========== OVERALL SEO SCORE ==========")
    print("Score:", score_results["score"], "/ 100")
    print("Grade:", score_results["grade"])

    # Step 3: Display results
    print("\n========== SEO AUDIT REPORT ==========")

    for metric, details in seo_results.items():
        print(f"\n{metric.upper()}")
        for key, value in details.items():
            print(f"{key}: {value}")

    print("\n========== AUDIT COMPLETED ==========")


if __name__ == "__main__":
    website = "https://www.python.org"
    run_audit(website)

