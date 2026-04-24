import requests
from bs4 import BeautifulSoup
import re


def scrape_website(url):
    headers = {
        # FIX: Use a real browser User-Agent to avoid bot-blocking
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        # Remove script and style tags before extracting text
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        return soup.get_text(separator=" ")

    except requests.exceptions.RequestException as e:
        print(f"Scraping error: {e}")
        return ""


def clean_text(text):
    text = re.sub(r'<[^>]*?>', '', text)       # Remove HTML tags
    text = re.sub(r'http\S+', '', text)         # Remove URLs
    text = re.sub(r'[^a-zA-Z0-9 .,\-]', '', text)  # FIX: Keep punctuation
    text = re.sub(r'\s+', ' ', text)            # Collapse whitespace
    return text.strip()
