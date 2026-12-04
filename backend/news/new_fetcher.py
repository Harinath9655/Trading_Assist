
import requests

from config_old import NEWS_API_KEY


BASE_URL = "https://newsapi.org/v2/everything"


def fetch_news(company_name):

    if not NEWS_API_KEY:
        print("NewsAPI key is missing.")
        return []

    if not company_name:
        return []

    params = {
        "q": company_name,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": 10,
        "apiKey": NEWS_API_KEY
    }

    try:

        response = requests.get(
            BASE_URL,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        if data.get("status") != "ok":
            print("NewsAPI error:", data.get("message"))
            return []

        articles = []

        for article in data.get("articles", []):

            title = article.get("title")
            description = article.get("description")

            if not title or title == "[Removed]":
                continue

            articles.append({

                "title": title,
                "description": description or "",
                "source": (
                    article.get("source", {}).get("name") or "Unknown"
                ),
                "published": article.get("publishedAt"),
                "url": article.get("url")

            })

        return articles

    except requests.exceptions.Timeout:
        print("NewsAPI request timed out.")
        return []

    except requests.exceptions.RequestException as error:
        print("NewsAPI request error:", error)
        return []

    except (ValueError, KeyError, TypeError) as error:
        print("NewsAPI response error:", error)
        return []
