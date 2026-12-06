
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse


def fetch_page(url):
    """
    Fetch a webpage and extract basic SEO information.
    """

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; SEOAuditBot/1.0)"
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=15
        )

        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Extract page title
        title_tag = soup.find("title")
        title = title_tag.get_text(strip=True) if title_tag else ""

        # Extract meta description
        meta_tag = soup.find(
            "meta",
            attrs={"name": "description"}
        )

        meta_description = (
            meta_tag.get("content", "").strip()
            if meta_tag else ""
        )

        # Extract H1 headings
        h1_tags = soup.find_all("h1")
        h1_headings = [
            heading.get_text(strip=True)
            for heading in h1_tags
        ]

        # Extract images
        images = soup.find_all("img")

        image_data = [
            {
                "src": urljoin(url, img.get("src", "")),
                "alt": img.get("alt", "")
            }
            for img in images
        ]

        # Extract internal links
        domain = urlparse(url).netloc

        internal_links = []

        for link in soup.find_all("a", href=True):
            absolute_url = urljoin(url, link["href"])
            parsed_url = urlparse(absolute_url)

            if (
                parsed_url.scheme in ("http", "https")
                and parsed_url.netloc == domain
            ):
                internal_links.append(absolute_url)

        return {
            "url": url,
            "status_code": response.status_code,
            "title": title,
            "title_length": len(title),
            "meta_description": meta_description,
            "meta_description_length": len(meta_description),
            "h1_headings": h1_headings,
            "images": image_data,
            "internal_links": list(set(internal_links))
        }

    except requests.RequestException as error:
        return {
            "url": url,
            "error": str(error)
        }


if __name__ == "__main__":
    website = "https://www.python.org"

    result = fetch_page(website)

    print("\n===== WEBSITE CRAWLER RESULT =====")
    print(result)

def check_broken_links(links, max_links=None):
    """
    Check internal links for HTTP errors.
    """

    broken_links = []

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; SEOAuditBot/1.0)"
    }

    checked_links = set()

    links_to_check = links if max_links is None else links[:max_links]
    for link in links_to_check:

        if link in checked_links:
            continue

        checked_links.add(link)

        try:
            response = requests.get(
                link,
                headers=headers,
                timeout=10,
                allow_redirects=True
            )

            if response.status_code >= 400:
                broken_links.append({
                    "url": link,
                    "status_code": response.status_code
                })

        except requests.RequestException as error:
            broken_links.append({
                "url": link,
                "error": str(error)
            })

    return {
        "checked_links": len(checked_links),
        "broken_links": broken_links,
        "broken_count": len(broken_links)
    }
if __name__ == "__main__":
    test_links = [
        "https://www.python.org/this-page-does-not-exist-12345"
    ]

    test_result = check_broken_links(test_links)

    print("\n===== BROKEN LINK TEST =====")
    print(test_result)
