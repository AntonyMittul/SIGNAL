from collections.abc import Iterable

CATEGORY_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Artificial Intelligence", ("artificial intelligence", "generative ai", "llm", "large language model", "openai", "gemini")),
    ("Machine Learning", ("machine learning", "deep learning", "neural network", "inference")),
    ("Data Science", ("data science", "analytics", "data platform", "data center")),
    ("Software Engineering", ("software engineering", "developer", "programming", "github", "open source", "cloud computing")),
    ("Cybersecurity", ("cybersecurity", "cyber security", "ransomware", "malware", "zero-day", "vulnerability")),
    ("Startups and Business", ("startup", "venture capital", "funding", "ipo", "acquisition")),
    ("Research and Innovation", ("research", "quantum", "robotics", "biotech", "scientists")),
)


def classify_article(title: str, source_domain: str = "", extra_text: Iterable[str] = ()) -> str:
    haystack = " ".join((title, source_domain, *extra_text)).casefold()
    for category, keywords in CATEGORY_RULES:
        if any(keyword in haystack for keyword in keywords):
            return category
    return "Technology"
