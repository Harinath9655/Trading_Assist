#from data.fetch_data import save_to_csv
from Scanner.market_Scanner import scan_market
from analysis.Score import calculate_score, print_score_report
from analysis.analyzer import analyse_all_indicators
from analysis.recommendation import generate_recommendation, print_recommendation
from data.fetch_data import fetch_Stock_Data
from indicators.indicators import calculate_all_indicators
'''
symbol = input("Enter NSE Symbol: ").upper()
data = fecth_Stock_Data(symbol)
calculate_all_indicators(data)
analysis_report = analyse_all_indicators(data)
score_report = calculate_score(analysis_report)
print_score_report(score_report)
recommendation_report=generate_recommendation(score_report)
print_recommendation(recommendation_report)

if data is not None:
    print(data.tail())
    filename = f"{symbol}.csv"
    save_to_csv(data,filename)
    print(data.tail())

from database.database import Base, engine
from database.models import Company

Base.metadata.create_all(bind=engine)

print("Tables created successfully!")'''

from utils.validators import validate_symbol
from utils.constants import DEFAULT_PERIOD
from utils.logger import logger
from data.fetch_data import fetch_Stock_Data

symbol = input("Enter Symbol: ")

symbol = validate_symbol(symbol)

logger.info(f"Downloading {symbol}")

data = fetch_Stock_Data(symbol, DEFAULT_PERIOD)

print(data.tail())
#scan_market()