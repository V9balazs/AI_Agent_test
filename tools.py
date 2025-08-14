from datetime import datetime

from ddgs import DDGS
from langchain.tools import Tool, StructuredTool
from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper
from pydantic import BaseModel, Field


def ddg_search(query: str) -> str:
    """Search DuckDuckGo for information."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
            if results:
                formatted_results = []
                for result in results:
                    formatted_results.append(
                        f"Title: {result.get('title', 'N/A')}\nSnippet: {result.get('body', 'N/A')}\nURL: {result.get('href', 'N/A')}\n"
                    )
                return "\n---\n".join(formatted_results)
            else:
                return "No search results found."
    except Exception as e:
        return f"Search failed: {str(e)}"


def save_to_text(content: str):
    """Save research content to a file with timestamp."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    filename = f"research_output_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    formatted_text = f"--- Research Output ---\nTimestamp: {timestamp}\n\n{content}\n\n"

    with open(filename, "w", encoding="utf-8") as f:
        f.write(formatted_text)

    return f"Research data successfully saved to {filename}"


save_tool = Tool(
    name="save_text_to_file",
    func=save_to_text,
    description="Saves research content to a text file. Pass the complete research data as a single string parameter.",
)

search_tool = Tool(
    name="search",
    func=ddg_search,
    description="Search the web for information using DuckDuckGo",
)

api_wrapper = WikipediaAPIWrapper(top_k_results=5, doc_content_chars_max=100)
wiki_tool = WikipediaQueryRun(api_wrapper=api_wrapper)
