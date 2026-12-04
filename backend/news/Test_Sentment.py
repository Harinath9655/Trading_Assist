from news.news_Service import get_news_report, print_news_report
from news.test import company_name

report = get_news_report(company_name)

print_news_report(report)