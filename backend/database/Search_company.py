from database.database import SessionLocal
from database.models import Company


def search_company(symbol):

    db = SessionLocal()

    company = db.query(Company).filter(
        Company.symbol == symbol.upper()
    ).first()

    db.close()

    return company


if __name__ == "__main__":

    symbol = input("Enter Symbol: ")

    company = search_company(symbol)

    if company:
        print(company.company_name)
    else:
        print("Company Not Found")