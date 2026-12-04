from sqlalchemy.exc import IntegrityError
from database.database import SessionLocal
from database.models import Company


def insert_company(symbol, company_name, exchange, sector, industry):

    db = SessionLocal()

    try:
        company = Company(
            symbol=symbol,
            company_name=company_name,
            exchange=exchange,
            sector=sector,
            industry=industry
        )

        db.add(company)
        db.commit()

        print("Company inserted successfully!")

    except IntegrityError:

        db.rollback()

        print("Company already exists!")

    finally:

        db.close()


if __name__ == "__main__":
    insert_company(
        "ICICIBANK.NS",
        "ICICI Bank",
        "NSE",
        "Banking",
        "Private Bank"
    )

    insert_company(
        "SBIN.NS",
        "State Bank of India",
        "NSE",
        "Banking",
        "Public Bank"
    )

    insert_company(
        "LT.NS",
        "Larsen & Toubro",
        "NSE",
        "Engineering",
        "Construction"
    )

    insert_company(
        "ITC.NS",
        "ITC Limited",
        "NSE",
        "FMCG",
        "Consumer Goods"
    )

    insert_company(
        "HINDUNILVR.NS",
        "Hindustan Unilever",
        "NSE",
        "FMCG",
        "Consumer Goods"
    )

    insert_company(
        "ASIANPAINT.NS",
        "Asian Paints",
        "NSE",
        "Chemicals",
        "Paints"
    )

    insert_company(
        "MARUTI.NS",
        "Maruti Suzuki",
        "NSE",
        "Automobile",
        "Passenger Vehicles"
    )

    insert_company(
        "TATAMOTORS.NS",
        "Tata Motors",
        "NSE",
        "Automobile",
        "Automobiles"
    )

    insert_company(
        "BAJFINANCE.NS",
        "Bajaj Finance",
        "NSE",
        "Financial Services",
        "NBFC"
    )

    insert_company(
        "AXISBANK.NS",
        "Axis Bank",
        "NSE",
        "Banking",
        "Private Bank"
    )

    insert_company(
        "KOTAKBANK.NS",
        "Kotak Mahindra Bank",
        "NSE",
        "Banking",
        "Private Bank"
    )

    insert_company(
        "SUNPHARMA.NS",
        "Sun Pharmaceutical",
        "NSE",
        "Healthcare",
        "Pharmaceuticals"
    )

    insert_company(
        "DRREDDY.NS",
        "Dr. Reddy's Laboratories",
        "NSE",
        "Healthcare",
        "Pharmaceuticals"
    )

    insert_company(
        "ULTRACEMCO.NS",
        "UltraTech Cement",
        "NSE",
        "Construction Materials",
        "Cement"
    )

    insert_company(
        "POWERGRID.NS",
        "Power Grid Corporation",
        "NSE",
        "Utilities",
        "Power Transmission"
    )

    insert_company(
        "NTPC.NS",
        "NTPC",
        "NSE",
        "Utilities",
        "Power Generation"
    )