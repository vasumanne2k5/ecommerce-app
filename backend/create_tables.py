from database import Base, engine
import models  # importing makes Python "see" our drawer designs

Base.metadata.create_all(bind=engine)
print("Tables created!")