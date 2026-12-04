from database.database import SessionLocal
from database.models import Company


def get_all_companies():

    db = SessionLocal()

    companies = db.query(Company).all()

    db.close()

    return companies