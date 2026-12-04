
from database.database import Base, engine
import database.models

Base.metadata.create_all(bind=engine)

print("Pending paper trades table is ready.")
