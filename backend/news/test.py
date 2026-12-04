from news.new_fetcher import fetch_news

company_name = input("Enter the company name: ")
news = fetch_news(company_name)

for article in news:

    print("=" * 50)

    print(article["title"])

    print(article["source"])

    print(article["published"])

    print(article["url"])