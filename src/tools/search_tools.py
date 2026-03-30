"""
Research tools using free APIs (no API keys required)
"""

from langchain_community.tools import DuckDuckGoSearchRun, WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper
from langchain_community.tools import ArxivQueryRun
from langchain_community.utilities import ArxivAPIWrapper
from typing import List
import requests


class PubMedSearch:
    """Custom PubMed search tool using NCBI E-utilities API"""

    def __init__(self, top_k_results: int = 5, doc_content_chars_max: int = 4000):
        self.name = "pubmed_search"
        self.top_k_results = top_k_results
        self.doc_content_chars_max = doc_content_chars_max
        self.base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"

    def invoke(self, query: str) -> str:
        """Search PubMed for biomedical literature"""
        try:
            # Search for PMIDs
            search_url = f"{self.base_url}/esearch.fcgi"
            params = {
                "db": "pubmed",
                "term": query,
                "retmax": self.top_k_results,
                "retmode": "json",
            }

            response = requests.get(search_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            pmids = data.get("esearchresult", {}).get("idlist", [])

            if not pmids:
                return f"No PubMed results found for: {query}"

            # Fetch summaries
            fetch_url = f"{self.base_url}/esummary.fcgi"
            params = {
                "db": "pubmed",
                "id": ",".join(pmids),
                "retmode": "json",
            }

            response = requests.get(fetch_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            results = []
            result_data = data.get("result", {})

            for pmid in pmids:
                if pmid in result_data:
                    article = result_data[pmid]
                    title = article.get("title", "No title")
                    authors_list = article.get("authors", [])
                    if authors_list and isinstance(authors_list, list):
                        authors = ", ".join(
                            [a.get("name", "Unknown") for a in authors_list[:3]]
                        )
                        if len(authors_list) > 3:
                            authors += " et al."
                    else:
                        authors = "Unknown authors"
                    journal = article.get("fulljournalname") or article.get(
                        "source", "Unknown journal"
                    )
                    pubdate = article.get("pubdate", "")
                    year = pubdate.split()[0] if pubdate else "Unknown year"

                    result_str = f"- **{title}**\n"
                    result_str += f"  Authors: {authors}\n"
                    result_str += f"  Journal: {journal} ({year})\n"
                    result_str += f"  PMID: {pmid}\n"
                    result_str += f"  URL: https://pubmed.ncbi.nlm.nih.gov/{pmid}/\n"

                    results.append(result_str)

            if not results:
                return f"No detailed results found for: {query}"

            output = f"Found {len(results)} PubMed articles for '{query}':\n\n"
            output += "\n".join(results)

            return output[: self.doc_content_chars_max]

        except requests.exceptions.RequestException as e:
            return f"PubMed search error: {str(e)}"
        except Exception as e:
            return f"PubMed search error: {str(e)}"


def get_search_tools() -> List:
    """Return free search tools that don't require API keys"""

    duckduckgo = DuckDuckGoSearchRun(
        name="duckduckgo_search",
        description="Search the web using DuckDuckGo. Returns search results from the web.",
    )

    wikipedia = WikipediaQueryRun(
        name="wikipedia_search",
        description="Search Wikipedia for encyclopedia articles on any topic.",
        api_wrapper=WikipediaAPIWrapper(top_k_results=5),
    )

    arxiv = ArxivQueryRun(
        name="arxiv_search",
        description="Search arXiv for academic papers and scientific articles.",
        api_wrapper=ArxivAPIWrapper(top_k_results=5),
    )

    pubmed = PubMedSearch(top_k_results=5, doc_content_chars_max=4000)

    return [duckduckgo, wikipedia, arxiv, pubmed]


def get_available_tools_info() -> dict:
    """Return information about available tools"""
    return {
        "duckduckgo": "Search the web for general information, news, and websites",
        "wikipedia": "Search Wikipedia for encyclopedia articles",
        "arxiv": "Search arXiv for academic and scientific papers (physics, math, CS)",
        "pubmed": "Search PubMed for biomedical and life sciences literature (medical, health, biology)",
    }
