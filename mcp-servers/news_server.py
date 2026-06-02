import os
import json
import requests
from mcp.server.fastmcp import FastMCP

app = FastMCP("news-server")


@app.tool()
def get_news(topic: str, page_size: int = 5) -> str:
    """Get recent news articles about a topic.

    Parameters:
    topic (str): the topic to search for
    page_size (int): number of articles to return (default 5)
    """
    api_key = os.environ.get("NEWS_API_KEY")
    if not api_key:
        return json.dumps({"error": "NEWS_API_KEY environment variable not set"})

    url = "https://newsapi.org/v2/everything"
    params = {
        "q": topic,
        "pageSize": page_size,
        "language": "en",
        "sortBy": "publishedAt",
        "apiKey": api_key,
    }

    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        articles = data.get("articles", [])

        if not articles:
            return json.dumps({"message": f"No news articles found for '{topic}'"})

        results = []
        for a in articles:
            results.append({
                "title": a.get("title"),
                "source": a.get("source", {}).get("name"),
                "published": a.get("publishedAt"),
                "description": a.get("description"),
                "url": a.get("url"),
            })
        return json.dumps(results, indent=2)
    except requests.RequestException as e:
        return json.dumps({"error": f"NewsAPI request failed: {str(e)}"})
    except Exception as e:
        return json.dumps({"error": str(e)})


if __name__ == "__main__":
    app.run(transport="stdio")
