"""
CrawlMind AI - Security Guard
Protects against SSRF (Server-Side Request Forgery), private network probes, and malicious URLs.
"""

import ipaddress
import socket
from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode
from app.config import settings

# Disallowed private and special IPv4/IPv6 networks
BLOCKED_NETWORKS = [
    ipaddress.ip_network("0.0.0.0/8"),          # Current network (local broadcast)
    ipaddress.ip_network("10.0.0.0/8"),         # Private RFC1918
    ipaddress.ip_network("100.64.0.0/10"),      # Shared Address Space (Carrier NAT)
    ipaddress.ip_network("127.0.0.0/8"),        # Loopback
    ipaddress.ip_network("169.254.0.0/16"),     # Link-local
    ipaddress.ip_network("172.16.0.0/12"),      # Private RFC1918
    ipaddress.ip_network("192.0.0.0/24"),       # IETF Protocol Assignments
    ipaddress.ip_network("192.0.2.0/24"),       # Documentation (TEST-NET-1)
    ipaddress.ip_network("192.168.0.0/16"),     # Private RFC1918
    ipaddress.ip_network("198.18.0.0/15"),      # Network benchmark testing
    ipaddress.ip_network("198.51.100.0/24"),    # Documentation (TEST-NET-2)
    ipaddress.ip_network("203.0.113.0/24"),     # Documentation (TEST-NET-3)
    ipaddress.ip_network("224.0.0.0/4"),        # Multicast
    ipaddress.ip_network("240.0.0.0/4"),        # Reserved
    ipaddress.ip_network("255.255.255.255/32"), # Limited broadcast
    ipaddress.ip_network("::1/128"),            # IPv6 Loopback
    ipaddress.ip_network("fc00::/7"),           # IPv6 Unique Local
    ipaddress.ip_network("fe80::/10"),          # IPv6 Link-local
]

# Query parameters to strip for normalization (tracking, analytics, session ids)
TRACKING_PARAMS = {
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "fbclid", "gclid", "ref", "source", "affiliate", "sessionId", "session_id"
}


def normalize_url(url: str) -> str:
    """
    Normalizes a URL to ensure duplicate URLs in different representations match:
    - Lowercases scheme and hostname
    - Removes default ports (:80 for http, :443 for https)
    - Removes URL fragments (#section)
    - Removes tracking/analytics query parameters
    - Normalizes trailing slashes on root domains
    """
    if not url:
        return ""
    
    url = url.strip()
    parsed = urlparse(url)
    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()
    
    # Strip default ports
    if scheme == "http" and netloc.endswith(":80"):
        netloc = netloc[:-3]
    elif scheme == "https" and netloc.endswith(":443"):
        netloc = netloc[:-4]
        
    path = parsed.path or "/"
    # Clean multiple consecutive slashes
    while "//" in path:
        path = path.replace("//", "/")
        
    # Strip tracking parameters from query string
    if parsed.query:
        query_pairs = parse_qsl(parsed.query, keep_blank_values=False)
        cleaned_pairs = [(k, v) for k, v in query_pairs if k.lower() not in TRACKING_PARAMS]
        cleaned_pairs.sort()  # Sort query params for consistent hashing
        query = urlencode(cleaned_pairs)
    else:
        query = ""
        
    # Reassemble without fragment
    return urlunparse((scheme, netloc, path, parsed.params, query, ""))


def get_domain(url: str) -> str:
    """Extracts the registered domain or host from a URL."""
    parsed = urlparse(url)
    return parsed.netloc.lower().split(":")[0]


def is_safe_url(url: str, check_dns: bool = True) -> tuple[bool, str]:
    """
    Validates a URL against SSRF vulnerabilities:
    - Checks supported HTTP / HTTPS protocols
    - Prevents file://, gopher://, javascript:, dict://, etc.
    - Blocks loopback, private, link-local, and reserved IP ranges.
    Returns: (is_safe: bool, reason: str)
    """
    if not url:
        return False, "Empty URL"
        
    try:
        parsed = urlparse(url)
    except Exception as e:
        return False, f"Invalid URL structure: {e}"
        
    # Check scheme
    if parsed.scheme.lower() not in settings.ALLOWED_SCHEMES:
        return False, f"Disallowed scheme '{parsed.scheme}'. Only {settings.ALLOWED_SCHEMES} are permitted."
        
    hostname = parsed.hostname
    if not hostname:
        return False, "Missing hostname in URL."
        
    hostname = hostname.lower()
    if hostname in settings.BLOCKED_DOMAINS:
        return False, f"Domain '{hostname}' is explicitly blocked (SSRF safeguard)."
        
    # Check if hostname is directly an IP literal (e.g. 127.0.0.1, 192.168.1.1)
    try:
        ip_obj = ipaddress.ip_address(hostname)
        for blocked_net in BLOCKED_NETWORKS:
            if ip_obj in blocked_net:
                return False, f"IP literal {hostname} is in prohibited private range {blocked_net} (SSRF Blocked)."
    except ValueError:
        # Not a raw IP literal, it is a domain name
        pass

    # Optional live DNS resolution check
    if check_dns and settings.VERIFY_DNS:
        try:
            addr_info = socket.getaddrinfo(hostname, None)
            for entry in addr_info:
                ip_str = entry[4][0]
                ip_obj = ipaddress.ip_address(ip_str)
                for blocked_net in BLOCKED_NETWORKS:
                    if ip_obj in blocked_net:
                        return False, f"Resolved IP {ip_str} falls into prohibited private range {blocked_net} (SSRF Blocked)."
        except socket.gaierror:
            # If in offline/testing environment, allow domain if it is syntactically valid
            if settings.ENVIRONMENT == "test":
                return True, "Safe URL (test mode unresolvable DNS allowed)"
            return False, f"DNS resolution failed for hostname '{hostname}'."
        except Exception as e:
            return False, f"IP security validation error: {e}"
            
    return True, "Safe URL"
