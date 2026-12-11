from database import SessionLocal
import models

toys = [
    {"name": "Teddy Bear", "description": "Soft and cuddly brown teddy bear", "price": 499, "stock": 25},
    {"name": "Wooden Train Set", "description": "Colourful wooden train with 20 tracks", "price": 1299, "stock": 10},
    {"name": "Building Blocks 100pc", "description": "100 colourful building blocks for creative play", "price": 799, "stock": 40},
    {"name": "Remote Control Car", "description": "Fast red racing car with remote control", "price": 1899, "stock": 8},
    {"name": "Jigsaw Puzzle 500pc", "description": "A 500 piece puzzle of a jungle scene", "price": 349, "stock": 30},
    {"name": "Doll House", "description": "Pink doll house with furniture", "price": 2499, "stock": 5},
    {"name": "Football", "description": "Size 5 football for outdoor play", "price": 599, "stock": 50},
    {"name": "Art & Craft Kit", "description": "Crayons, paints and paper for little artists", "price": 449, "stock": 20},
]

db = SessionLocal()
if db.query(models.Product).count() == 0:
    db.add_all([models.Product(**toy) for toy in toys])
    db.commit()
    print(f"Added {len(toys)} toys!")
else:
    print("Shelves already have toys, nothing added.")
db.close()