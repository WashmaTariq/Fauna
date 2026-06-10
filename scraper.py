import re
from urllib.parse import quote

import requests
from bs4 import BeautifulSoup

WIKI_API_URL = "https://en.wikipedia.org/w/api.php"
GOOGLE_SEARCH_URL = "https://www.google.com/search"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


def _clean_text(text):
    text = re.sub(r"\[\d+\]", "", text)
    return text.strip()


def fetch_animal_summary(animal_name):
    if not animal_name:
        return None

    params = {
        "action": "query",
        "format": "json",
        "prop": "extracts",
        "titles": animal_name,
        "exintro": True,
        "explaintext": True,
        "redirects": True,
    }

    try:
        response = requests.get(WIKI_API_URL, headers=HEADERS, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError):
        return None

    pages = data.get("query", {}).get("pages", {})
    for page in pages.values():
        extract = page.get("extract")
        if extract:
            cleaned = _clean_text(extract)
            if len(cleaned) > 0 and "may refer to" not in cleaned.lower():
                return cleaned
    return None


def query_google_snippet(query):
    if not query:
        return None

    # Google search is used as a second online data source.
    # The snippet helps the app gather fresh context for the guessed animal.
    params = {"q": query, "hl": "en"}
    try:
        response = requests.get(GOOGLE_SEARCH_URL, headers=HEADERS, params=params, timeout=10)
        response.raise_for_status()
    except requests.RequestException:
        return None

    soup = BeautifulSoup(response.text, "html.parser")
    snippet = None
    candidates = soup.select("div.BNeawe.s3v9rd.AP7Wnd, div.kno-rdesc span")
    for element in candidates:
        text = _clean_text(element.get_text())
        if text and len(text) > 60:
            snippet = text
            break

    if not snippet:
        fallback = soup.find("div", class_="VwiC3b")
        if fallback:
            snippet = _clean_text(fallback.get_text())

    return snippet


def fetch_online_animal_insights(animal_name):
    wiki_summary = fetch_animal_summary(animal_name)
    google_snippet = query_google_snippet(f"{animal_name} animal")

    if wiki_summary:
        if google_snippet and google_snippet not in wiki_summary:
            return f"{wiki_summary}\n\nGoogle says: {google_snippet}"
        return wiki_summary

    return google_snippet
