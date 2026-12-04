from database.database import SessionLocal
from database.models import Company

db = SessionLocal()

companies = db.query(Company).all()

for company in companies:

    print("=" * 40)
    print("ID        :", company.id)
    print("Symbol    :", company.symbol)
    print("Company   :", company.company_name)
    print("Exchange  :", company.exchange)
    print("Sector    :", company.sector)
    print("Industry  :", company.industry)

db.close()