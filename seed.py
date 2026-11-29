from shop.models import Category, Product

data = {
    "Groceries": [
        ("Sugar 1kg", 4000, 5000, 50, 10),
        ("Rice 1kg", 4500, 5500, 40, 10),
        ("Cooking oil 1L", 7000, 8500, 25, 8),
        ("Wheat flour 1kg", 3500, 4500, 30, 10),
    ],
    "Drinks": [
        ("Soda 500ml", 1200, 2000, 60, 12),
        ("Mineral water 500ml", 800, 1500, 8, 12),
        ("Milk 500ml", 1500, 2000, 20, 8),
    ],
    "Hygiene": [
        ("Bar soap", 2000, 2500, 35, 10),
        ("Toothpaste", 3500, 4500, 6, 8),
        ("Toilet paper (roll)", 1000, 1500, 45, 10),
    ],
}

for cat_name, items in data.items():
    category, _ = Category.objects.get_or_create(name=cat_name)
    for name, buy, sell, qty, threshold in items:
        Product.objects.get_or_create(
            name=name,
            defaults={
                "category": category,
                "buying_price": buy,
                "selling_price": sell,
                "quantity": qty,
                "low_stock_threshold": threshold,
            },
        )

print("Products in database:", Product.objects.count())