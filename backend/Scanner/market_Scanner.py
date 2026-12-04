from analysis.Score import calculate_score
from analysis.analyzer import analyse_all_indicators
from data.fetch_data import fetch_Stock_Data
from database.company_service import get_all_companies
from indicators.indicators import calculate_all_indicators


def scan_market():

    companies = get_all_companies()

    results = []

    for company in companies:

        print(f"Scanning {company.symbol}")

        data = fetch_Stock_Data(company.symbol)

        if data is None or data.empty:
            continue

        data = calculate_all_indicators(data)

        analysis = analyse_all_indicators(data)

        score = calculate_score(analysis)

        results.append({
            "symbol": company.symbol,
            "company": company.company_name,
            "score": score
        })

    return results