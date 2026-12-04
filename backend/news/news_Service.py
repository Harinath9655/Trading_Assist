
import time
import logging
from copy import deepcopy
from threading import Lock

from news.new_fetcher import fetch_news
from news.sentiment import analyze_sentiment


logger = logging.getLogger(__name__)

NEWS_CACHE = {}
CACHE_DURATION = 60
cache_lock = Lock()


def get_news_for_company(company_name):

    if not isinstance(company_name, str) or not company_name.strip():
        return {
            "company": company_name,
            "news": [],
            "sentiment": None
        }

    company_name = company_name.strip()

    cache_key = company_name.upper()

    # 1. Check cached news.
    current_time = time.monotonic()

    with cache_lock:

        cached = NEWS_CACHE.get(cache_key)

        if cached:

            cached_report, cached_time = cached

            if current_time - cached_time < CACHE_DURATION:
                return deepcopy(cached_report)

            del NEWS_CACHE[cache_key]

    try:

        logger.info("Fetching news for %s", company_name)

        # 2. Fetch news.
        news = fetch_news(company_name) or []

        # 3. Analyze sentiment.
        sentiment = analyze_sentiment(news)

        if sentiment is None:
            sentiment = {
                "positive": 0,
                "negative": 0,
                "neutral": 0
            }

        # 4. Prepare response.
        report = {
            "company": company_name,
            "news": news,
            "sentiment": sentiment
        }

        # 5. Cache the response.
        with cache_lock:

            NEWS_CACHE[cache_key] = (
                deepcopy(report),
                time.monotonic()
            )

        return report

    except Exception:

        logger.exception(
            "News service error for %s",
            company_name
        )

        return {
            "company": company_name,
            "news": [],
            "sentiment": None
        }


# Preserve compatibility with existing code.
def get_news_report(company_name):
    return get_news_for_company(company_name)


def print_news_report(report):

    print("=" * 100)
    print("                      COMPANY NEWS REPORT")
    print("=" * 100)

    print(f"Company : {report.get('company', 'N/A')}")

    sentiment = report.get("sentiment")

    if sentiment:

        print(f"Positive News : {sentiment.get('positive', 0)}")
        print(f"Negative News : {sentiment.get('negative', 0)}")
        print(f"Neutral News  : {sentiment.get('neutral', 0)}")

    else:
        print("Sentiment unavailable.")

    print("=" * 100)

    news = report.get("news") or []

    if not news:
        print("No news found.")
        return

    for i, article in enumerate(news, start=1):

        print(f"\nArticle {i}")
        print("-" * 100)

        print(f"Title       : {article.get('title', 'N/A')}")
        print(f"Source      : {article.get('source', 'N/A')}")
        print(f"Published   : {article.get('published', 'N/A')}")
        print(f"Description : {article.get('description', 'N/A')}")
        print(f"URL         : {article.get('url', 'N/A')}")

    print("\n" + "=" * 100)
