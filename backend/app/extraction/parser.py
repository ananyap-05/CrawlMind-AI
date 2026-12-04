"""
CrawlMind AI - Smart Content Extractor & HTML Cleaner
Extracts clean text, metadata, discovers hyperlinks, and computes SHA-256 hashes for duplicate detection.
"""

import hashlib
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from app.core.security import normalize_url, is_safe_url


class ExtractedPage:
    def __init__(
        self,
        url: str,
        title: str,
        clean_text: str,
        content_hash: str,
        word_count: int,
        discovered_links: list[str],
        http_status: int = 200,
        response_time_ms: float = 0.0,
    ):
        self.url = url
        self.title = title
        self.clean_text = clean_text
        self.content_hash = content_hash
        self.word_count = word_count
        self.discovered_links = discovered_links
        self.http_status = http_status
        self.response_time_ms = response_time_ms


def extract_content_and_links(
    url: str,
    html: str,
    http_status: int = 200,
    response_time_ms: float = 0.0
) -> ExtractedPage:
    """
    Parses raw HTML:
    - Removes non-content boilerplate elements (scripts, styles, navbars, footers).
    - Extracts clean semantic text and page title.
    - Resolves relative links to absolute URLs and applies SSRF security filters.
    - Computes a SHA-256 hash of the cleaned text for duplicate prevention.
    """
    soup = BeautifulSoup(html, "lxml" if "lxml" in BeautifulSoup.__dict__ else "html.parser")
    
    # Extract title
    title_tag = soup.find("title")
    title = title_tag.get_text().strip() if title_tag else "Untitled Page"
    
    # Remove boilerplate and script tags
    for tag in soup(["script", "style", "nav", "footer", "header", "noscript", "svg", "form", "aside"]):
        tag.decompose()
        
    # Extract text from headings and paragraphs
    text_blocks = []
    for element in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6", "p", "li"]):
        txt = element.get_text().strip()
        if txt and len(txt) > 20:  # Ignore tiny navigation fragments
            text_blocks.append(txt)
            
    clean_text = "\n\n".join(text_blocks)
    if not clean_text:
        # Fallback to general get_text if specific semantic tags are sparse
        clean_text = soup.get_text(separator=" ", strip=True)
        
    word_count = len(clean_text.split())
    
    # SHA-256 content hash for duplicate detection
    content_hash = hashlib.sha256(clean_text.encode("utf-8")).hexdigest()
    
    # Discover outbound links
    discovered_links = []
    for a_tag in soup.find_all("a", href=True):
        raw_href = a_tag["href"].strip()
        # Resolve relative URL to absolute URL
        absolute_link = urljoin(url, raw_href)
        normalized = normalize_url(absolute_link)
        
        # Verify safe scheme and valid URL
        if normalized and (normalized.startswith("http://") or normalized.startswith("https://")):
            safe, _ = is_safe_url(normalized)
            if safe and normalized not in discovered_links and normalized != normalize_url(url):
                discovered_links.append(normalized)
                
    return ExtractedPage(
        url=url,
        title=title[:500],
        clean_text=clean_text,
        content_hash=content_hash,
        word_count=word_count,
        discovered_links=discovered_links,
        http_status=http_status,
        response_time_ms=response_time_ms
    )
