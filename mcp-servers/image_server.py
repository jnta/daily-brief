import os
import json
import requests
from mcp.server.fastmcp import FastMCP

app = FastMCP("image-server")


@app.tool()
def search_image(query: str, count: int = 1) -> str:
    """Search for images related to a query via Unsplash.

    Parameters:
    query (str): search terms
    count (int): number of images to return (default 1)
    """
    api_key = os.environ.get("IMAGE_API_KEY")
    if not api_key:
        return json.dumps({"error": "IMAGE_API_KEY environment variable not set"})

    try:
        url = "https://api.unsplash.com/search/photos"
        params = {"query": query, "per_page": count, "client_id": api_key}
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        if not data.get("results"):
            return json.dumps({"message": f"No images found for '{query}'"})

        results = []
        for img in data["results"]:
            results.append({
                "description": img.get("description") or img.get("alt_description"),
                "url": img["urls"]["regular"],
                "credit": img["user"]["name"],
                "credit_link": img["user"]["links"]["html"],
            })
        return json.dumps(results, indent=2)
    except requests.RequestException as e:
        return json.dumps({"error": f"Unsplash request failed: {str(e)}"})
    except Exception as e:
        return json.dumps({"error": str(e)})


if __name__ == "__main__":
    app.run(transport="stdio")
