from database import SessionLocal
import models

# (name, description, price in ₹, stock, category, brand)
PRODUCTS = [
    # ---- Electronics ----
    ("Wireless Earbuds", "Bluetooth 5.3 earbuds with 24-hour battery case", 1499, 40, "Electronics", "SonicWave"),
    ("Bluetooth Speaker", "Portable waterproof speaker with deep bass", 2299, 18, "Electronics", "SonicWave"),
    ("10000mAh Power Bank", "Slim fast-charging power bank with two ports", 1199, 60, "Electronics", "Voltix"),
    ("USB-C Fast Charger 30W", "Compact wall charger for phones and tablets", 799, 75, "Electronics", "Voltix"),
    ("Smart Watch", "Fitness tracker with heart-rate and sleep tracking", 2999, 0, "Electronics", "TimeTrek"),
    ("Wireless Mouse", "Quiet-click wireless mouse for work and play", 649, 55, "Electronics", "ClickPro"),
    # ---- Fashion ----
    ("Men's Cotton T-Shirt", "Soft round-neck t-shirt in everyday colours", 499, 120, "Fashion", "UrbanLine"),
    ("Women's Denim Jacket", "Classic blue denim jacket with a relaxed fit", 1799, 22, "Fashion", "UrbanLine"),
    ("Running Shoes", "Lightweight cushioned shoes for daily runs", 2499, 30, "Fashion", "StrideX"),
    ("Canvas Backpack", "Roomy 25L backpack with laptop pocket", 999, 45, "Fashion", "PackMate"),
    ("UV Sunglasses", "Polarised sunglasses with UV400 protection", 699, 4, "Fashion", "SunSide"),
    # ---- Home & Kitchen ----
    ("Non-stick Frying Pan", "26 cm induction-friendly pan", 899, 35, "Home & Kitchen", "CookWell"),
    ("Steel Water Bottle 1L", "Insulated bottle keeps drinks cold for 24 hours", 549, 80, "Home & Kitchen", "HydroGo"),
    ("Ceramic Mug Set of 4", "Four glossy coffee mugs in assorted colours", 699, 28, "Home & Kitchen", "HomeNest"),
    ("Cotton Bedsheet Double", "Double bedsheet with two pillow covers", 1199, 25, "Home & Kitchen", "HomeNest"),
    ("LED Desk Lamp", "Dimmable lamp with three colour modes", 899, 3, "Home & Kitchen", "Lumo"),
    # ---- Books ----
    ("Learn Python the Easy Way", "A beginner-friendly guide to programming", 599, 50, "Books", "Maple Press"),
    ("Budgeting Basics", "Simple habits to manage your money", 349, 40, "Books", "Maple Press"),
    ("Mystery at Maple Lane", "A page-turning detective novel", 299, 65, "Books", "Lantern Books"),
    ("The Home Chef's Handbook", "100 easy recipes for busy weeknights", 499, 33, "Books", "Lantern Books"),
    # ---- Beauty & Personal Care ----
    ("Aloe Vera Face Wash", "Gentle daily cleanser for all skin types", 199, 90, "Beauty & Personal Care", "PureGlow"),
    ("Vitamin C Serum", "Brightening serum with 10% vitamin C", 599, 38, "Beauty & Personal Care", "PureGlow"),
    ("Sunscreen SPF 50", "Lightweight, non-greasy sun protection", 449, 70, "Beauty & Personal Care", "SunSide"),
    ("Beard Trimmer", "Cordless trimmer with 10 length settings", 1299, 20, "Beauty & Personal Care", "TrimTech"),
    # ---- Sports & Fitness ----
    ("Yoga Mat 6mm", "Non-slip, cushioned mat with carry strap", 699, 42, "Sports & Fitness", "FlexFit"),
    ("Adjustable Dumbbell Set", "Home gym dumbbells, 2 x 10 kg", 2999, 12, "Sports & Fitness", "FlexFit"),
    ("Skipping Rope", "Adjustable speed rope with foam handles", 249, 100, "Sports & Fitness", "FlexFit"),
    ("Badminton Racket Set", "Two rackets, three shuttlecocks and a bag", 1099, 26, "Sports & Fitness", "SmashPro"),
    ("Football Size 5", "Durable football for grass and turf", 599, 50, "Sports & Fitness", "SmashPro"),
    # ---- Toys & Games ----
    ("Teddy Bear", "Soft and cuddly brown teddy bear", 499, 25, "Toys & Games", "CuddleCo"),
    ("Building Blocks 100pc", "Colourful blocks for creative play", 799, 40, "Toys & Games", "BrickBuddies"),
    ("Remote Control Car", "Fast red racing car with remote", 1899, 8, "Toys & Games", "SpeedyToys"),
    ("Jigsaw Puzzle 500pc", "A 500 piece jungle scene puzzle", 349, 30, "Toys & Games", "PuzzleWorks"),
]

print("This will DELETE all products, carts and orders (users are kept).")
if input("Type YES to continue: ") != "YES":
    print("Cancelled. Nothing changed.")
    raise SystemExit

db = SessionLocal()

# delete in a safe order (things that point at products go first)
db.query(models.CartItem).delete()
db.query(models.OrderItem).delete()
db.query(models.Order).delete()
db.query(models.Product).delete()

db.add_all([
    models.Product(name=n, description=d, price=p, stock=s, category=c, brand=b)
    for (n, d, p, s, c, b) in PRODUCTS
])
db.commit()

categories = {row[4] for row in PRODUCTS}
print(f"Added {len(PRODUCTS)} products in {len(categories)} categories!")
db.close()