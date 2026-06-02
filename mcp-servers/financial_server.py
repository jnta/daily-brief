import json
from mcp.server.fastmcp import FastMCP
import yfinance as yf

app = FastMCP("financial-server")


@app.tool()
def get_stock_price(ticker: str) -> str:
    """Get current stock price for a ticker symbol.

    Parameters:
    ticker (str): stock ticker symbol (e.g. AAPL, MSFT)
    """
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        price = (
            info.get("currentPrice")
            or info.get("regularMarketPrice")
            or info.get("previousClose")
        )
        return json.dumps({
            "ticker": ticker.upper(),
            "name": info.get("longName") or info.get("shortName") or ticker,
            "price": price,
            "change": info.get("regularMarketChange"),
            "change_percent": info.get("regularMarketChangePercent"),
        }, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Failed to fetch stock data: {str(e)}"})


@app.tool()
def get_market_overview() -> str:
    """Get overview of major market indices (S&P 500, Dow Jones, NASDAQ)."""
    indices = {"S&P 500": "^GSPC", "Dow Jones": "^DJI", "NASDAQ": "^IXIC"}
    results = {}
    for name, ticker in indices.items():
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            price = (
                info.get("currentPrice")
                or info.get("regularMarketPrice")
                or info.get("previousClose")
            )
            results[name] = {
                "price": price,
                "change": info.get("regularMarketChange"),
                "change_percent": info.get("regularMarketChangePercent"),
            }
        except Exception as e:
            results[name] = {"error": str(e)}
    return json.dumps(results, indent=2)


if __name__ == "__main__":
    app.run(transport="stdio")
