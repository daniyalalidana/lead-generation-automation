"""
Configuration management for lead generation automation.
Centralized settings for easy modification across environments.
"""
import os
from dataclasses import dataclass
from typing import List


@dataclass
class ScraperConfig:
    """Scraper configuration with production-grade defaults."""
    
    # Request settings
    timeout: int = 15
    max_retries: int = 3
    retry_delay: float = 2.0  # seconds
    backoff_factor: float = 2.0  # exponential backoff multiplier
    
    # Concurrency settings
    max_concurrent_requests: int = 50  # Optimized for Fedora Linux
    request_delay: float = 0.5  # Delay between requests to same domain
    
    # Anti-detection settings
    rotate_user_agents: bool = True
    use_proxies: bool = False
    proxy_list: List[str] = None
    
    # Email extraction settings
    max_pages_per_site: int = 3  # Homepage, Contact, About
    follow_contact_links: bool = True
    
    # Memory management
    chunk_size: int = 100  # Process CSV in chunks
    use_generator: bool = True
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "lead_generation.log"
    
    # File paths
    input_csv: str = "dentist_leads_with_sites.csv"
    output_csv: str = "upwork_portfolio_final.csv"
    
    def __post_init__(self):
        """Validate configuration on initialization."""
        if self.max_concurrent_requests > 100:
            raise ValueError("max_concurrent_requests should not exceed 100 to prevent system overload")
        if self.timeout < 5:
            raise ValueError("timeout should be at least 5 seconds for reliable scraping")


# User agent rotation pool (real browser signatures)
USER_AGENTS = [
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Fedora; Linux x86_64; rv:122.0) Gecko/20100101 Firefox/122.0',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0',
    'Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
]

# Common email patterns to filter out (junk/spam)
EMAIL_EXCLUSIONS = [
    'sentry', 'example', 'test', 'noreply', 'no-reply',
    'latofonts', 'wix', 'domain', 'placeholder', 'sample',
    'admin@site', 'info@domain', 'webmaster@', 'postmaster@'
]

# Common contact page patterns (order matters - most specific first)
CONTACT_PAGE_PATTERNS = [
    'contact-us', 'contact_us', 'contactus', 'contact',
    'get-in-touch', 'reach-us', 'about-us', 'about',
    'appointment', 'book-appointment', 'schedule'
]
