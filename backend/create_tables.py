
from database.database import Base, engine
from database import models

# Importing models registers all existing and new tables
Base.metadata.create_all(bind=engine)

print("Database tables initialized successfully!")
