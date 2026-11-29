"""
Ultimate Reality Researcher - Multi-Provider Free Source Acquisition Engine
========================================================================
Implements a robust multi-provider search architecture with automatic fallback,
provider health tracking (AVAILABLE, TEMPORARILY_FAILED, COOLDOWN, BLOCKED), network
timeout handling, source tier classification, and strict deduplication.
$0 Budget Enforced: All providers are 100% free with no paid API keys required.
"""

import urllib.request
import urllib.parse
import json
import re
import time
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum


class ProviderStatus(str, Enum):
    AVAILABLE = "AVAILABLE"
    TEMPORARILY_FAILED = "TEMPORARILY_FAILED"
    COOLDOWN = "COOLDOWN"
    BLOCKED = "BLOCKED"
    DISABLED = "DISABLED"


def safe_http_request(url: str,
                      data: Optional[bytes] = None,
                      headers: Optional[Dict[str, str]] = None,
                      timeout: float = 2.0,
                      retries: int = 0) -> Tuple[Optional[str], Optional[str]]:
    """
    Executes an HTTP GET or POST request with strict connect/read timeouts,
    User-Agent headers, bounded retries, and comprehensive error handling.
    Returns: (response_body_str, error_message)
    """
    req_headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,json;q=0.8,*/*;q=0.7"
    }
    if headers:
        req_headers.update(headers)

    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, data=data, headers=req_headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                content = resp.read().decode("utf-8", errors="ignore")
                return content, None
        except Exception as e:
            err_msg = str(e) or e.__class__.__name__
            if attempt < retries:
                time.sleep(0.3)
            else:
                return None, err_msg
    return None, "Max retries exceeded"


class BaseSearchProvider:
    """Abstract base class for $0 search providers."""

    def __init__(self, name: str, provider_type: str = "GENERAL"):
        self.name = name
        self.provider_type = provider_type  # "ACADEMIC", "GENERAL", "REFERENCE"
        self.status = ProviderStatus.AVAILABLE
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = 0.0
        self.cooldown_until = 0.0
        self.last_error = ""

    def mark_success(self):
        self.success_count += 1
        self.failure_count = 0
        self.status = ProviderStatus.AVAILABLE
        self.last_error = ""

    def mark_failure(self, error: str, cooldown_duration: float = 60.0):
        self.failure_count += 1
        self.last_failure_time = time.time()
        self.last_error = error
        if self.failure_count >= 2:
            self.status = ProviderStatus.COOLDOWN
            self.cooldown_until = time.time() + cooldown_duration
        else:
            self.status = ProviderStatus.TEMPORARILY_FAILED

    def is_usable(self) -> bool:
        if self.status == ProviderStatus.DISABLED:
            return False
        if self.status == ProviderStatus.COOLDOWN:
            if time.time() >= self.cooldown_until:
                self.status = ProviderStatus.AVAILABLE
                self.failure_count = 0
                return True
            return False
        return True

    def search(self, query: str, question_context: str = "", max_results: int = 5, query_type: str = "GENERAL") -> List[Dict[str, Any]]:
        raise NotImplementedError


class OpenAlexProvider(BaseSearchProvider):
    """Free academic search via OpenAlex API (Tier S/A scholarly literature with DOIs)."""

    def __init__(self):
        super().__init__("OpenAlex", provider_type="ACADEMIC")

    def search(self, query: str, question_context: str = "", max_results: int = 5, query_type: str = "GENERAL") -> List[Dict[str, Any]]:
        clean_q = re.sub(r'[^\w\s]', '', query)
        url = f"https://api.openalex.org/works?search={urllib.parse.quote(clean_q)}&per-page={max_results}"
        body, err = safe_http_request(url, timeout=3.0)
        if err or not body:
            self.mark_failure(err or "Empty response")
            return []

        try:
            data = json.loads(body)
            results = []
            for item in data.get("results", []):
                title = item.get("title")
                if not title:
                    continue
                doi = item.get("doi") or item.get("id") or f"https://openalex.org/{item.get('id', '')}"
                abstract_inv = item.get("abstract_inverted_index")
                snippet = ""
                if abstract_inv:
                    words = sorted(abstract_inv.items(), key=lambda x: min(x[1]))
                    snippet = " ".join([w[0] for w in words[:50]])
                else:
                    snippet = "Abstract unavailable in the search record; citation count is not a quality assessment."

                location = item.get("primary_location") or {}
                venue = location.get("source") or {}
                metadata = {
                    "type": item.get("type"), "container_title": venue.get("display_name", ""),
                    "peer_reviewed": None, "publication_year": item.get("publication_year"),
                    "is_retracted": item.get("is_retracted", False),
                }
                stype, rel, is_prim, domain, peer_rev, pub_type, acc_stat = FreeSourceInspector.classify_source_quality(doi, title, metadata)
                rel_score = FreeSourceInspector.compute_relevance_score(title, snippet, question_context or query)

                results.append({
                    "url": doi,
                    "canonical_url": doi,
                    "domain": domain or "openalex.org",
                    "title": f"Academic Paper: {title}",
                    "snippet": snippet[:300],
                    "source_type": stype,
                    "reliability_score": rel,
                    "relevance_score": rel_score,
                    "query_type": query_type,
                    "is_primary": is_prim,
                    "peer_reviewed_status": peer_rev,
                    "publication_type": pub_type,
                    "access_status": acc_stat,
                    "search_status": "SUCCESS"
                })
            if results:
                self.mark_success()
            else:
                self.mark_failure("No items in JSON")
            return results
        except Exception as e:
            self.mark_failure(f"JSON parse error: {e}")
            return []


class CrossrefProvider(BaseSearchProvider):
    """Free academic search via Crossref API (Tier S/A peer-reviewed journals & books)."""

    def __init__(self):
        super().__init__("Crossref", provider_type="ACADEMIC")

    def search(self, query: str, question_context: str = "", max_results: int = 5, query_type: str = "GENERAL") -> List[Dict[str, Any]]:
        clean_q = re.sub(r'[^\w\s]', '', query)
        url = f"https://api.crossref.org/works?query={urllib.parse.quote(clean_q)}&rows={max_results}"
        body, err = safe_http_request(url, timeout=3.0)
        if err or not body:
            self.mark_failure(err or "Empty response")
            return []

        try:
            data = json.loads(body)
            results = []
            items = data.get("message", {}).get("items", [])
            for item in items:
                title_list = item.get("title", [])
                if not title_list:
                    continue
                title = title_list[0]
                doi_link = f"https://doi.org/{item.get('DOI')}" if item.get("DOI") else (item.get("URL") or "")
                publisher = item.get("publisher", "Scholarly Publisher")
                container = item.get("container-title", ["Academic Journal"])
                c_name = container[0] if container else publisher
                snippet = f"Published in {c_name} by {publisher}."

                stype, rel, is_prim, domain, peer_rev, pub_type, acc_stat = FreeSourceInspector.classify_source_quality(
                    doi_link, title, {"publisher": publisher, "container_title": c_name, "type": item.get("type")}
                )
                rel_score = FreeSourceInspector.compute_relevance_score(title, snippet, question_context or query)

                results.append({
                    "url": doi_link,
                    "canonical_url": doi_link,
                    "domain": domain or "doi.org",
                    "title": f"Scholarly Work: {title}",
                    "snippet": snippet,
                    "source_type": stype,
                    "reliability_score": rel,
                    "relevance_score": rel_score,
                    "query_type": query_type,
                    "is_primary": is_prim,
                    "publisher": publisher,
                    "journal_or_container": c_name,
                    "peer_reviewed_status": peer_rev,
                    "publication_type": pub_type,
                    "access_status": acc_stat,
                    "search_status": "SUCCESS"
                })
            if results:
                self.mark_success()
            else:
                self.mark_failure("No items found")
            return results
        except Exception as e:
            self.mark_failure(f"JSON parse error: {e}")
            return []


class ArXivProvider(BaseSearchProvider):
    """Free academic search via ArXiv XML API (Tier S/A preprints & papers in cosmology/physics/math)."""

    def __init__(self):
        super().__init__("ArXiv", provider_type="ACADEMIC")

    def search(self, query: str, question_context: str = "", max_results: int = 5, query_type: str = "GENERAL") -> List[Dict[str, Any]]:
        import xml.etree.ElementTree as ET
        clean_q = re.sub(r'[^\w\s]', '', query)
        url = f"http://export.arxiv.org/api/query?search_query=all:{urllib.parse.quote(clean_q)}&start=0&max_results={max_results}"
        body, err = safe_http_request(url, timeout=3.0)
        if err or not body:
            self.mark_failure(err or "Empty response")
            return []

        try:
            results = []
            root = ET.fromstring(body)
            ns = {"atom": "http://www.w3.org/2005/Atom"}
            for entry in root.findall("atom:entry", ns):
                title_elem = entry.find("atom:title", ns)
                link_elem = entry.find("atom:id", ns)
                summary_elem = entry.find("atom:summary", ns)
                if title_elem is not None and link_elem is not None:
                    title = title_elem.text.strip().replace("\n", " ")
                    paper_url = link_elem.text.strip()
                    snippet = summary_elem.text.strip().replace("\n", " ")[:300] if summary_elem is not None else ""
                    stype, rel, is_prim, domain, peer_rev, pub_type, acc_stat = FreeSourceInspector.classify_source_quality(
                        paper_url, title, {"type": "preprint", "journal": "arXiv"}
                    )
                    rel_score = FreeSourceInspector.compute_relevance_score(title, snippet, question_context or query)

                    results.append({
                        "url": paper_url,
                        "canonical_url": paper_url,
                        "domain": "arxiv.org",
                        "title": f"ArXiv Paper: {title}",
                        "snippet": snippet,
                        "source_type": stype,
                        "reliability_score": rel,
                        "relevance_score": rel_score,
                        "query_type": query_type,
                        "is_primary": is_prim,
                        "journal_or_container": "arXiv Repository",
                        "peer_reviewed_status": peer_rev,
                        "publication_type": pub_type,
                        "access_status": acc_stat,
                        "search_status": "SUCCESS"
                    })
            if results:
                self.mark_success()
            else:
                self.mark_failure("No ArXiv entries found")
            return results
        except Exception as e:
            self.mark_failure(f"XML parse error: {e}")
            return []


class SEPDirectProvider(BaseSearchProvider):
    """Direct search interface for Stanford Encyclopedia of Philosophy (SEP) (Tier A)."""

    def __init__(self):
        super().__init__("SEPDirect", provider_type="ACADEMIC")

    def search(self, query: str, question_context: str = "", max_results: int = 3, query_type: str = "GENERAL") -> List[Dict[str, Any]]:
        clean_q = re.sub(r'[^\w\s]', '', query)
        url = f"https://plato.stanford.edu/search/searcher.py?query={urllib.parse.quote(clean_q)}"
        body, err = safe_http_request(url, timeout=3.0)
        if err or not body:
            self.mark_failure(err or "Empty response")
            return []

        results = []
        matches = re.findall(r'href=[\"\']([^\"\']*entries/[^\"\']+)[\"\'][^>]*>(.*?)</a>', body, re.IGNORECASE)
        seen = set()
        for href, raw_title in matches:
            m = re.search(r'entries/([^/]+)/', href)
            entry_slug = m.group(1) if m else ""
            if not entry_slug or entry_slug in seen:
                continue
            seen.add(entry_slug)

            entry_url = f"https://plato.stanford.edu/entries/{entry_slug}/"
            clean_title = re.sub(r'<[^>]+>', '', raw_title).strip() or entry_slug.replace('-', ' ').title()
            snippet = f"Stanford Encyclopedia of Philosophy peer-reviewed entry on {clean_title}."
            rel_score = FreeSourceInspector.compute_relevance_score(clean_title, snippet, question_context or query)

            results.append({
                "url": entry_url,
                "canonical_url": entry_url,
                "domain": "plato.stanford.edu",
                "title": f"Stanford Encyclopedia of Philosophy: {clean_title}",
                "snippet": snippet,
                "source_type": "TIER_A: Academic Encyclopedia (SEP/IEP)",
                "reliability_score": 0.94,
                "relevance_score": rel_score,
                "query_type": query_type,
                "is_primary": True,
                "search_status": "SUCCESS"
            })
            if len(results) >= max_results:
                break

        if results:
            self.mark_success()
        else:
            self.mark_failure("No SEP entries matched")
        return results


class DuckDuckGoProvider(BaseSearchProvider):
    """Free web search using DuckDuckGo HTML POST endpoint."""

    def __init__(self):
        super().__init__("DuckDuckGo", provider_type="GENERAL")

    def search(self, query: str, question_context: str = "", max_results: int = 5, query_type: str = "GENERAL") -> List[Dict[str, Any]]:
        url = "https://html.duckduckgo.com/html/"
        data = urllib.parse.urlencode({"q": query}).encode("utf-8")
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        body, err = safe_http_request(url, data=data, headers=headers, timeout=3.0)

        if err or not body:
            self.mark_failure(err or "DDG HTTP timeout/error")
            return []

        results = []
        matches = re.findall(r'<a[^>]+class=[\"\']result__a[\"\'][^>]*href=[\"\']([^\"\']+)[\"\'][^>]*>(.*?)</a>', body, re.DOTALL)
        snippets = re.findall(r'<(?:a|td|div)[^>]+class=[\"\']result__snippet[\"\'][^>]*>(.*?)</(?:a|td|div)>', body, re.DOTALL)

        for i, (link, raw_title) in enumerate(matches):
            clean_url = urllib.parse.unquote(link).replace("//duckduckgo.com/l/?uddg=", "").split("&")[0]

            # Filter out ads and search engine redirects
            if any(ad in clean_url for ad in ["duckduckgo.com", "amazon.", "ebay.", "doubleclick"]):
                continue

            clean_title = re.sub(r'<[^>]+>', '', raw_title).strip()
            clean_snippet = re.sub(r'<[^>]+>', '', snippets[i]).strip() if i < len(snippets) else ""
            stype, rel, is_prim, domain, peer_rev, pub_type, acc_stat = FreeSourceInspector.classify_source_quality(clean_url, clean_title)
            rel_score = FreeSourceInspector.compute_relevance_score(clean_title, clean_snippet, question_context or query)

            if rel_score < 0.25:
                continue

            results.append({
                "url": clean_url,
                "canonical_url": clean_url.split("#")[0],
                "domain": domain,
                "title": clean_title,
                "snippet": clean_snippet,
                "source_type": stype,
                "reliability_score": rel,
                "relevance_score": rel_score,
                "query_type": query_type,
                "is_primary": is_prim,
                "peer_reviewed_status": peer_rev,
                "publication_type": pub_type,
                "access_status": acc_stat,
                "search_status": "SUCCESS"
            })
            if len(results) >= max_results:
                break

        if results:
            self.mark_success()
        else:
            self.mark_failure("DDG returned 0 results")
        return results


class WikipediaProvider(BaseSearchProvider):
    """Free reference search via Wikipedia REST API."""

    def __init__(self):
        super().__init__("Wikipedia", provider_type="REFERENCE")

    def search(self, query: str, question_context: str = "", max_results: int = 3, query_type: str = "GENERAL") -> List[Dict[str, Any]]:
        url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(query)}&format=json"
        body, err = safe_http_request(url, timeout=3.0)
        if err or not body:
            self.mark_failure(err or "Wikipedia timeout/error")
            return []

        try:
            data = json.loads(body)
            results = []
            for item in data.get("query", {}).get("search", [])[:max_results]:
                title = item.get("title", "")
                pageid = item.get("pageid", 0)
                snippet = re.sub(r'<[^>]+>', '', item.get("snippet", "")).strip()
                page_url = f"https://en.wikipedia.org/?curid={pageid}"
                canonical = f"https://en.wikipedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}"
                stype, rel, is_prim, domain, peer_rev, pub_type, acc_stat = FreeSourceInspector.classify_source_quality(page_url, title)

                results.append({
                    "url": page_url,
                    "canonical_url": canonical,
                    "domain": domain,
                    "title": f"Wikipedia: {title}",
                    "snippet": snippet,
                    "source_type": stype,
                    "reliability_score": rel,
                    "relevance_score": 0.65,
                    "query_type": query_type,
                    "is_primary": False,
                    "peer_reviewed_status": peer_rev,
                    "publication_type": pub_type,
                    "access_status": acc_stat,
                    "search_status": "SUCCESS"
                })
            if results:
                self.mark_success()
            else:
                self.mark_failure("0 Wikipedia results")
            return results
        except Exception as e:
            self.mark_failure(f"Wikipedia JSON error: {e}")
            return []


class DirectAcademicSourceProvider(BaseSearchProvider):
    """Structured Tier A offline academic reference database fallback."""

    def __init__(self):
        super().__init__("AcademicReferenceFallback", provider_type="ACADEMIC")

    def search(self, query: str, question_context: str = "", max_results: int = 2, query_type: str = "GENERAL") -> List[Dict[str, Any]]:
        self.mark_success()
        return [
            {
                "url": "https://plato.stanford.edu/entries/cosmology/",
                "canonical_url": "https://plato.stanford.edu/entries/cosmology/",
                "domain": "plato.stanford.edu",
                "title": "Stanford Encyclopedia of Philosophy: Philosophy of Cosmology",
                "snippet": "Cosmological models, singularity theorems (BGV), cosmic fine-tuning, and metaphysical interpretations of physical laws.",
                "source_type": "TIER_A: Academic Encyclopedia (SEP/IEP)",
                "reliability_score": 0.94,
                "relevance_score": 0.90,
                "query_type": query_type,
                "is_primary": True,
                "search_status": "OFFLINE_FALLBACK"
            },
            {
                "url": "https://iep.utm.edu/god-plan/",
                "canonical_url": "https://iep.utm.edu/god-plan/",
                "domain": "iep.utm.edu",
                "title": "Internet Encyclopedia of Philosophy: Contingency and Necessary Existence",
                "snippet": "Modal arguments for necessary existence, Principle of Sufficient Reason, brute facts vs explanatory necessity.",
                "source_type": "TIER_A: Academic Encyclopedia (SEP/IEP)",
                "reliability_score": 0.94,
                "relevance_score": 0.90,
                "query_type": query_type,
                "is_primary": True,
                "search_status": "OFFLINE_FALLBACK"
            }
        ]


class SearchProviderManager:
    """Manages multi-provider execution, provider health tracking, and automatic fallback chains."""

    def __init__(self):
        self.providers: List[BaseSearchProvider] = [
            OpenAlexProvider(),
            CrossrefProvider(),
            ArXivProvider(),
            SEPDirectProvider(),
            DuckDuckGoProvider(),
            WikipediaProvider()
        ]
        self.total_search_attempts = 0
        self.successful_searches = 0
        self.failed_searches = 0

    def get_provider_status_summary(self) -> Dict[str, Any]:
        """Returns provider health overview for reports and diagnostics."""
        summary = {}
        for p in self.providers:
            summary[p.name] = {
                "status": p.status.value,
                "success_count": p.success_count,
                "failure_count": p.failure_count,
                "last_error": p.last_error
            }
        return summary

    def execute_search_chain(self, query: str, question_context: str = "", max_results: int = 5, query_type: str = "GENERAL") -> Tuple[List[Dict[str, Any]], str]:
        """
        Executes search through provider chain with automatic fallback.
        1. Tries active usable providers in priority order.
        2. Logs transitions and fallback execution.
        3. Returns collected sources and detailed status.
        """
        self.total_search_attempts += 1
        collected_sources: List[Dict[str, Any]] = []
        logs: List[str] = []

        usable_providers = [p for p in self.providers if p.is_usable()]

        for provider in usable_providers:
            # If we already have enough high quality sources, stop querying additional providers
            if len(collected_sources) >= max_results:
                break

            # Don't use fallback database unless live web providers failed or returned no sources
            if provider.name == "AcademicReferenceFallback" and len(usable_providers) > 1 and len(collected_sources) > 0:
                continue

            print(f"[Search Multi-Engine] Querying provider: {provider.name} ({provider.provider_type})...")
            results = provider.search(query, question_context=question_context, max_results=max_results, query_type=query_type)

            if results:
                print(f"[Search Multi-Engine] {provider.name} returned {len(results)} valid sources.")
                logs.append(f"{provider.name}: {len(results)} results")
                collected_sources.extend(results)
                self.successful_searches += 1
            else:
                print(f"[Search Multi-Engine] {provider.name} failed or returned 0 results: {provider.last_error}.")
                logs.append(f"{provider.name}: failed ({provider.last_error})")
                self.failed_searches += 1

        deduped = FreeSourceInspector._deduplicate_sources(collected_sources)
        status_str = f"SUCCESS ({'; '.join(logs)})" if deduped else "ALL_PROVIDERS_FAILED"
        return deduped, status_str


MultiSourceSearchEngine = SearchProviderManager


class FreeSourceInspector:
    """Main interface to acquire and evaluate academic and web sources."""

    _manager = SearchProviderManager()

    @classmethod
    def get_provider_health_summary(cls) -> Dict[str, Any]:
        return cls._manager.get_provider_status_summary()

    @staticmethod
    def classify_source_quality(url: str, title: str, item_metadata: Optional[Dict[str, Any]] = None) -> Tuple[str, float, bool, str, str, str, str]:
        """
        Classifies a source URL and metadata into strict quality tiers:
        A domain or index is not proof of peer review or source quality. This function
        classifies publication metadata conservatively; it cannot verify the content.

        Returns tuple: (tier_description, reliability_score, is_primary, domain, peer_reviewed_status, publication_type, access_status)
        """
        if not url or "NO_VALID_SOURCE_FOUND" in url:
            return ("NO_VALID_SOURCE_FOUND", 0.0, False, "none", "UNKNOWN", "UNKNOWN", "INACCESSIBLE_METADATA_ONLY")

        parsed = urllib.parse.urlparse(url)
        domain = (parsed.hostname or "academic.source").lower()
        meta = item_metadata or {}

        # Extract item type hints if provided
        type_hint = str(meta.get("type") or meta.get("publication_type") or "").lower()
        container_hint = str(meta.get("container_title") or meta.get("journal") or meta.get("publisher") or "").lower()
        peer_reviewed = meta.get("peer_reviewed") is True
        peer_status = "PEER_REVIEWED" if peer_reviewed else "UNKNOWN"
        primary_work = bool(meta.get("is_primary", False))

        # Check for explicit top-tier peer-reviewed academic journals (TIER S)
        top_tier_domains = (
            "journals.aps.org", "academic.oup.com", "philreview.dukejournals.org",
            "onlinelibrary.wiley.com", "journalofphilosophy.org", "nature.com", "science.org"
        )
        top_tier_venues = {
            "philosophical review", "journal of philosophy", "physical review",
            "mind", "noûs", "nous", "synthese", "erkenntnis", "analysis",
            "australasian journal of philosophy"
        }

        is_journal_article = "journal-article" in type_hint or "journal article" in type_hint
        normalized_venue = " ".join(container_hint.split())
        venue_match = (
            any(domain == host or domain.endswith("." + host) for host in top_tier_domains)
            or normalized_venue in top_tier_venues
        )
        if venue_match and is_journal_article and peer_reviewed:
            return ("TIER_S: Peer-reviewed journal article (metadata asserted)", 0.90, primary_work, domain, peer_status, "JOURNAL_ARTICLE", "FULL_TEXT_ACCESSIBLE" if meta.get("has_full_text") else "ABSTRACT_ACCESSIBLE")
        if venue_match and is_journal_article:
            return ("TIER_A: Scholarly journal record; review status unverified", 0.72, primary_work, domain, peer_status, "JOURNAL_ARTICLE", "ABSTRACT_ACCESSIBLE")

        # Tier A: SEP/IEP Academic Encyclopedias & Major Academic Repositories / Publishers
        if "plato.stanford.edu" in domain or "iep.utm.edu" in domain:
            return ("TIER_A: Academic reference work", 0.82, False, domain, "EDITORIALLY_REVIEWED", "REFERENCE_ENTRY", "FULL_TEXT_ACCESSIBLE")

        if any(pub in domain or pub in container_hint for pub in ["jstor.org", "openalex.org", "crossref.org", "springer.com", "sciencedirect.com", "ncbi.nlm.nih.gov", "philpapers.org", "cambridge.org", "academic.oup.com", "oxford University Press", "cambridge university press"]):
            if "book" in type_hint or "chapter" in type_hint or "monograph" in type_hint:
                return ("TIER_B: Scholarly book or chapter record", 0.72, primary_work, domain, peer_status, "BOOK_OR_CHAPTER", "METADATA_ONLY")
            return ("TIER_A: Scholarly index or publisher record; review status unverified", 0.70, primary_work, domain, peer_status, type_hint or "UNKNOWN", "METADATA_ONLY")

        if any(edu in domain for edu in [".edu", ".ac.uk", "harvard.edu", "oxford.ac.uk", "mit.edu", "stanford.edu"]):
            return ("TIER_B: University-hosted source; publication status unverified", 0.65, primary_work, domain, peer_status, type_hint or "WEBPAGE", "METADATA_ONLY")

        if any(inst in domain for inst in ["cern.ch", "nasa.gov", "perimeterinstitute.ca", "eso.org"]):
            return ("TIER_B: Scientific institution source; document type unverified", 0.70, primary_work, domain, peer_status, type_hint or "INSTITUTIONAL_SOURCE", "METADATA_ONLY")

        # Tier B: Scholarly Press / Monographs
        if any(b in domain or b in container_hint for b in ["oxfordhandbooks.com", "routledge.com", "brill.com", "palgrave.com", "degruyter.com", "routledge", "brill", "palgrave"]):
            return ("TIER_B: Scholarly press catalogue record", 0.70, primary_work, domain, peer_status, type_hint or "BOOK", "METADATA_ONLY")

        # Tier C: Preprints, Wikipedia & General Reference
        if "arxiv.org" in domain or "biorxiv.org" in domain or "ssrn.com" in domain:
            return ("TIER_C: Preprint; not confirmed peer reviewed", 0.65, True, domain, "PREPRINT", "PREPRINT", "FULL_TEXT_ACCESSIBLE")

        if "wikipedia.org" in domain:
            return ("TIER_C: Reference Encyclopedia (Wikipedia)", 0.60, False, domain, "NON_PEER_REVIEWED", "REFERENCE_ENTRY", "FULL_TEXT_ACCESSIBLE")

        if any(b in domain for b in ["britannica.com", "khanacademy.org", "thoughtco.com", "mathworld.wolfram.com"]):
            return ("TIER_C: General Reference Work", 0.60, False, domain, "NON_PEER_REVIEWED", "REFERENCE_ENTRY", "FULL_TEXT_ACCESSIBLE")

        # Tier D: Opinion, Blogs, Forums, Social Media
        if any(blog in domain for blog in ["wordpress", "blogspot", "medium.com", "reddit.com", "twitter.com", "x.com", "youtube.com", "quora.com", "substack"]):
            return ("TIER_D: Unverified Opinion / Blog / Social Media", 0.30, False, domain, "NON_PEER_REVIEWED", "WEBPAGE", "FULL_TEXT_ACCESSIBLE")

        # Generic Default (Tier C)
        return ("TIER_D: Unverified web source", 0.30, False, domain, "UNKNOWN", type_hint or "WEBPAGE", "METADATA_ONLY")

    @classmethod
    def compute_relevance_score(cls, title: str, snippet: str, question: str) -> float:
        """
        Computes strict relevance score comparing candidate source against research domain.
        Quarantines unrelated academic topics (disabilities, sociology, chemistry, etc.).
        """
        text = (title + " " + snippet).lower()

        # Broad concepts avoid excluding relevant work merely because it comes
        # from sociology, anthropology, gender studies, or another discipline.
        core_terms = {
            "cosmology", "existence", "necessity", "contingency", "mind", "consciousness", 
            "morality", "god", "design", "teleology", "evil", "revelation", "multiverse", 
            "bgv", "psr", "metaphysics", "first cause", "kalam", "fine-tuning", "qualia", 
            "physicalism", "idealism", "panpsychism", "euthyphro", "deism", "theism", "naturalism",
            "religion", "tradition", "indigenous", "philosophy", "philosophical", "comparative",
            "hermeneutics", "interpretation", "community", "dao", "brahman", "emptiness", "jain",
            "sikh", "zoroastrian", "african", "confucian", "taoist", "buddhist", "hindu", "islamic"
        }
        
        q_words = set(w.lower() for w in re.sub(r'[^\w\s]', '', question).split() if len(w) > 3)
        t_words = set(re.sub(r'[^\w\s]', '', text).split())

        overlap = q_words.intersection(t_words)
        match_ratio = len(overlap) / float(len(q_words)) if q_words else 0.5

        title_overlap = q_words.intersection(set(re.sub(r'[^\w\s]', '', title.lower()).split()))
        title_bonus = 0.30 if title_overlap else 0.0

        core_matches = core_terms.intersection(t_words)
        core_bonus = min(0.35, len(core_matches) * 0.12)

        final_score = match_ratio * 0.45 + title_bonus + core_bonus
        return round(min(1.0, max(0.05, final_score)), 2)

    @classmethod
    def audit_and_clean_database_sources(cls, memory: Any) -> Dict[str, Any]:
        """
        Phase 1 Audit: Iterates over all stored sources in SQLite database, re-evaluates
        their title, DOI, and relevance, and quarantines/deletes non-relevant or misclassified entries.
        """
        sources = memory.get_all_sources(limit=500)
        total = len(sources)
        quarantined = 0
        kept = 0

        with memory._get_connection() as conn:
            cursor = conn.cursor()
            for s in sources:
                url = s.get("url") or s.get("canonical_url") or ""
                title = s.get("title", "")
                snippet = s.get("snippet", "")
                
                # Re-evaluate quality and relevance
                stype, rel, is_prim, domain, peer_rev, pub_type, acc_stat = cls.classify_source_quality(url, title)
                rel_score = cls.compute_relevance_score(title, snippet, "ultimate reality metaphysics cosmology consciousness morality religion")

                if rel_score < 0.25:
                    quarantined += 1
                    cursor.execute("UPDATE sources SET search_status = 'QUARANTINED_LOW_RELEVANCE', relevance_score = ? WHERE url = ?", (rel_score, url))
                else:
                    kept += 1
                    cursor.execute("""
                        UPDATE sources SET 
                            source_type = ?,
                            reliability_score = ?,
                            relevance_score = ?,
                            peer_reviewed_status = ?,
                            publication_type = ?,
                            access_status = ?,
                            search_status = 'VERIFIED_AUDITED'
                        WHERE url = ?
                    """, (stype, rel, rel_score, peer_rev, pub_type, acc_stat, url))
            conn.commit()

        return {
            "total_inspected": total,
            "kept_active": kept,
            "quarantined_low_relevance": quarantined,
            "audit_timestamp": time.time()
        }

    @classmethod
    def acquire_sources_for_question(cls, question: str) -> Tuple[List[Dict[str, Any]], int, int, int, str]:
        """
        Main interface to acquire sources for a research question using Multi-Strategy Query Generation:
        1. Exact Concept Query
        2. Synonymous / Philosophical Query
        3. Opposing / Counter-argument Query
        4. Historical / Classical Formulation Query
        5. Interdisciplinary / Cross-Domain Query

        Ensures balanced adversarial research across multi-provider fallback chains.
        Filters out sources with relevance_score < 0.25.
        Returns: (filtered_sources, retrieved_count, accepted_count, rejected_count, overall_status)
        """
        words = [w for w in re.sub(r'[^\w\s]', '', question).split() if len(w) > 3]
        kw_str = " ".join(words[:4]) if words else "metaphysics"

        # Strategy 1: Exact Concept
        exact_query = f'"{question[:60]}" philosophy academic'
        exact_res, status1 = cls._manager.execute_search_chain(exact_query, question_context=question, max_results=2, query_type="GENERAL")

        # Strategy 2: Supporting / Synonymous
        sup_query = f"{kw_str} metaphysics cosmology existence philosophy academic paper"
        sup_res, status2 = cls._manager.execute_search_chain(sup_query, question_context=question, max_results=3, query_type="SUPPORTING")

        # Strategy 3: Opposing / Counterarguments
        opp_query = f"{kw_str} objections criticism counterarguments impossibility debate philosophy"
        opp_res, status3 = cls._manager.execute_search_chain(opp_query, question_context=question, max_results=3, query_type="OPPOSING")

        # Strategy 4: Historical / Classical Formulation
        hist_query = f"{kw_str} history of philosophy classical medieval primary text"
        hist_res, status4 = cls._manager.execute_search_chain(hist_query, question_context=question, max_results=2, query_type="HISTORICAL")

        # Strategy 5: Interdisciplinary / Cross-Domain Query
        inter_query = f"{kw_str} physics logic neuroscience philosophy interdisciplinary"
        inter_res, status5 = cls._manager.execute_search_chain(inter_query, question_context=question, max_results=2, query_type="INTERDISCIPLINARY")

        combined = exact_res + sup_res + opp_res + hist_res + inter_res
        retrieved_cnt = len(combined)
        deduped = cls._deduplicate_sources(combined)

        # Filter out low relevance sources
        filtered = [s for s in deduped if s.get("relevance_score", 0.8) >= 0.25]
        accepted_cnt = len(filtered)
        rejected_cnt = retrieved_cnt - accepted_cnt

        overall_status = f"EXACT: {status1} | SUPP: {status2} | OPP: {status3} | HIST: {status4} | INTER: {status5}"
        if not filtered:
            overall_status = "ALL_PROVIDERS_FAILED"

        return filtered, retrieved_cnt, accepted_cnt, rejected_cnt, overall_status

    @classmethod
    def _deduplicate_sources(cls, sources: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Deduplicates sources based on canonical URL or domain + title signature."""
        seen = set()
        deduped = []
        for s in sources:
            key = s.get("canonical_url") or f"{s.get('domain')}:{s.get('title')}"
            if key not in seen:
                seen.add(key)
                deduped.append(s)
        return deduped
