from collections.abc import Iterable

# SIGNAL intentionally keeps a narrow editorial scope. An article that does not
# match one of these areas is rejected instead of being forced into Technology.
CATEGORY_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Artificial Intelligence", ("artificial intelligence", "generative ai", " ai ", "llm", "large language model", "openai", "gemini", "anthropic", "deepmind", "machine learning", "deep learning", "neural network")),
    ("Computer Science", ("computer science", "quantum computing", "quantum computer", "algorithm", "data structure", "distributed systems", "cryptography", "robotics", "research paper", "arxiv")),
    ("Software and Development", ("software engineering", "software development", "developer", "programming", "programmer", "github", "open source", "api", "database", "cloud computing", "kubernetes", "linux", "python", "javascript")),
    ("Cybersecurity", ("cybersecurity", "cyber security", "ransomware", "malware", "zero-day", "vulnerability", "phishing", "data breach", "information security")),
    ("Companies and Business", ("technology company", "tech company", "startup", "venture capital", "funding round", "ipo", "acquisition", "merger", "earnings", "revenue", "ceo", "fintech", "semiconductor", "chipmaker", "nvidia", "microsoft", "google", "apple", "amazon", "meta")),
    ("Technology", ("technology", "tech industry", "consumer electronics", "smartphone", "laptop", "gpu", "processor", "data center", "cloud", "5g", "internet of things")),
)


def classify_article(title: str, source_domain: str = "", extra_text: Iterable[str] = ()) -> str | None:
    haystack = f" {' '.join((title, source_domain, *extra_text)).casefold()} "
    for category, keywords in CATEGORY_RULES:
        if any(keyword in haystack for keyword in keywords):
            return category
    return None
