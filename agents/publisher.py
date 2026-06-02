from openai import OpenAI


def generate_article(
    topic: str,
    city: str,
    signals: dict,
    api_key: str,
    model: str = "gpt-4o-mini",
    base_url: str | None = None,
) -> str:
    """Use an LLM to turn collected signals into a well-written daily brief article."""
    client_kwargs: dict = {"api_key": api_key}
    if base_url:
        client_kwargs["base_url"] = base_url

    client = OpenAI(**client_kwargs)

    prompt = f"""You are a journalist writing a daily brief. Synthesise the data below into a readable article.

Topic: {topic}
City:  {city}

--- News ---
{signals.get('news', 'N/A')}

--- Weather ---
{signals.get('weather', 'N/A')}

--- Financial Markets ---
{signals.get('financial', 'N/A')}

--- Image ---
{signals.get('image', 'N/A')}

Write a well-structured Markdown article with:
- A headline (use ##)
- A lead paragraph that summarises the key story
- A developments section covering the news
- A local context section mentioning {city} and its weather
- A markets section
- A closing thought

Keep it concise but informative. Quote or reference data where relevant."""

    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
    )
    return response.choices[0].message.content
