"""
Live Web Search Tool
====================

Performs real-time web searches using DuckDuckGo (zero credentials required),
with automatic fallback to Serper (Google API) or Tavily if API keys are set.
"""

import json
import os
import urllib.parse
from typing import Optional
import requests
from bs4 import BeautifulSoup
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class WebSearchInput(BaseModel):
    """Input schema for web search queries."""

    query: str = Field(..., description="Keywords or topic to search on the public web.")


class WebSearchTool(BaseTool):
    """Gathers real-time external intelligence, vendor facts, and market trends."""

    name: str = "web_search"
    description: str = (
        "Search the internet for up-to-date market facts, vendor security standards, "
        "industry statistics, news, and external benchmarks."
    )
    args_schema: type[BaseModel] = WebSearchInput

    def _run(self, query: str) -> str:
        """Executes search with automatic multi-provider fallback."""
        # 1. Serper API (Google Search) if key configured
        serper_key = os.getenv("SERPER_API_KEY")
        if serper_key:
            res = self._search_serper(query, serper_key)
            if res:
                return res

        # 2. Tavily API if key configured
        tavily_key = os.getenv("TAVILY_API_KEY")
        if tavily_key:
            res = self._search_tavily(query, tavily_key)
            if res:
                return res

        # 3. Default: Live DuckDuckGo search (zero credentials needed)
        return self._search_duckduckgo(query)

    def _search_duckduckgo(self, query: str, max_results: int = 5) -> str:
        """Queries DuckDuckGo HTML endpoint and parses top organic results."""
        url = "https://html.duckduckgo.com/html/"
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
        }
        try:
            resp = requests.post(url, data={"q": query}, headers=headers, timeout=10)
            if resp.status_code != 200:
                return f"Web search unavailable (Status code: {resp.status_code})."

            soup = BeautifulSoup(resp.text, "html.parser")
            results = []

            for result in soup.select(".result"):
                title_elem = result.select_one(".result__title a")
                snippet_elem = result.select_one(".result__snippet")

                if title_elem and snippet_elem:
                    title = title_elem.get_text(strip=True)
                    snippet = snippet_elem.get_text(strip=True)
                    link = title_elem.get("href", "")

                    # Clean DuckDuckGo redirect link
                    if "uddg=" in link:
                        parsed = urllib.parse.parse_qs(urllib.parse.urlparse(link).query)
                        link = parsed.get("uddg", [link])[0]

                    results.append(f"- **{title}**\n  *URL*: {link}\n  *Summary*: {snippet}\n")
                    if len(results) >= max_results:
                        break

            if not results:
                return f"No relevant web results found for query: '{query}'."

            return f"### Web Search Intelligence for: '{query}'\n\n" + "\n".join(results)

        except Exception as exc:
            return f"Web search error: {str(exc)}"

    def _search_serper(self, query: str, api_key: str) -> Optional[str]:
        """Search using Serper Google Search API."""
        try:
            url = "https://google.serper.dev/search"
            headers = {"X-API-KEY": api_key, "Content-Type": "application/json"}
            resp = requests.post(url, headers=headers, json={"q": query, "num": 5}, timeout=10)
            data = resp.json()

            results = []
            for item in data.get("organic", [])[:5]:
                title = item.get("title", "")
                snippet = item.get("snippet", "")
                link = item.get("link", "")
                results.append(f"- **{title}**\n  *URL*: {link}\n  *Summary*: {snippet}\n")

            if results:
                return f"### Serper Google Results for: '{query}'\n\n" + "\n".join(results)
        except Exception:
            pass
        return None

    def _search_tavily(self, query: str, api_key: str) -> Optional[str]:
        """Search using Tavily AI Search API."""
        try:
            url = "https://api.tavily.com/search"
            resp = requests.post(
                url, json={"query": query, "api_key": api_key, "max_results": 5}, timeout=10
            )
            data = resp.json()

            results = []
            for item in data.get("results", [])[:5]:
                title = item.get("title", "")
                snippet = item.get("content", "")
                link = item.get("url", "")
                results.append(f"- **{title}**\n  *URL*: {link}\n  *Summary*: {snippet}\n")

            if results:
                return f"### Tavily AI Results for: '{query}'\n\n" + "\n".join(results)
        except Exception:
            pass
        return None


# Rebuild Pydantic schema for CrewAI tool compatibility
WebSearchTool.model_rebuild()
