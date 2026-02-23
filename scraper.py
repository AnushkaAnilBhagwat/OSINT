import requests
from bs4 import BeautifulSoup
from newspaper import Article
from urllib.parse import urljoin, urlparse

# ---------------------------
# OSINT-Friendly News Sources
# ---------------------------
NAVY_AI_SOURCES = {
    "US Navy": "https://www.navy.mil/Press-Office/News",
    "China Defense": "https://www.globaltimes.cn/tech",
    "Pakistan Tech": "https://tribune.com.pk/technology",
    "Naval News": "https://www.navalnews.com/naval-news/",
    "Defense News": "https://www.defensenews.com/"
}

# Add request headers to avoid blocking
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}


# ---------------------------------
# Get Clean Article Links Per Site
# ---------------------------------
def get_article_links(base_url: str, limit: int = 10):
    """
    Extract article links from a news listing page.
    Only keeps valid same-domain article links.
    """
    try:
        response = requests.get(base_url, headers=HEADERS, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        domain = urlparse(base_url).netloc

        links = set()

        for a in soup.find_all("a", href=True):
            href = a["href"]

            # Convert relative URLs to absolute
            full_url = urljoin(base_url, href)

            parsed = urlparse(full_url)

            # Keep only same-domain links
            if parsed.netloc == domain:

                # Basic article filtering logic
                if any(keyword in full_url.lower() for keyword in [
                    "news", "article", "202", "naval", "defense"
                ]):
                    links.add(full_url)

        return list(links)[:limit]

    except Exception as e:
        print(f"[ERROR] Failed to scrape {base_url}: {e}")
        return []


# ---------------------------------
# Extract Title + Article Text
# ---------------------------------
def fetch_article_content(url: str):
    """
    Download and parse article.
    Returns dictionary with title and text.
    """
    try:
        article = Article(url)
        article.download()
        article.parse()

        if len(article.text.strip()) < 200:
            return None  # Skip very short articles

        return {
            "title": article.title,
            "text": article.text,
            "url": url
        }

    except Exception as e:
        print(f"[ERROR] Failed to parse {url}: {e}")
        return None
