"""Official EFC menu (from the printed menu, prices in LKR).

Each item: (name, description, [(price label, price), ...], featured, available)
"""

# Real photos cut out of the printed menu (bundled in app/static/img/dishes)
DISH_IMAGES = {
 "Veg Burger": "img/dishes/efc-veg-burger.webp",
 "Spicy Burger": "img/dishes/efc-spicy-burger.webp",
 "Egg Burger": "img/dishes/efc-egg-burger.webp",
 "Fish Burger": "img/dishes/efc-fish-burger.webp",
 "Chicken Burger": "img/dishes/efc-chicken-burger.webp",
 "Chicken Burger Large": "img/dishes/efc-chicken-burger-large.webp",
 "Hot & Crispy Chicken Burger": "img/dishes/efc-hot-crispy-chicken-burger.webp",
 "Grilled Chicken Burger": "img/dishes/efc-grilled-chicken-burger.webp",
 "Grilled Beef Burger": "img/dishes/efc-grilled-beef-burger.webp",
 "Zinger Burger": "img/dishes/efc-zinger-burger.webp",
 "Double Delight Burger": "img/dishes/efc-double-delight-burger.webp",
 "Prawn Burger": "img/dishes/efc-prawn-burger.webp",
 "Tender Chicken": "img/dishes/efc-tender-chicken.webp",
 "Hot Wings": "img/dishes/efc-hot-wings.webp",
 "Family Pack": "img/dishes/efc-family-pack.webp",
 "Soup": "img/dishes/efc-soup.webp",
 "EFC Fish Roll (5 pcs)": "img/dishes/efc-efc-fish-roll-5-pcs.webp",
 "Mini Kivis (6 pcs)": "img/dishes/efc-mini-kivis-6-pcs.webp",
 "Crispy Nuggets (6 pcs)": "img/dishes/efc-crispy-nuggets-6-pcs.webp",
 "French Fries": "img/dishes/efc-french-fries.webp",
 "Beef Shawarma": "img/dishes/efc-beef-shawarma.webp",
 "Chicken Shawarma": "img/dishes/efc-chicken-shawarma.webp",
 "Chicken Submarine": "img/dishes/efc-chicken-submarine.webp",
 "Chicken Submarine Large": "img/dishes/efc-chicken-submarine-large.webp",
 "Beef Submarine": "img/dishes/efc-beef-submarine.webp",
 "Beef Submarine Large": "img/dishes/efc-beef-submarine-large.webp",
 "Chicken Basmati Fried Rice": "img/dishes/efc-chicken-basmati-fried-rice.webp",
 "Beef Basmati Fried Rice": "img/dishes/efc-beef-basmati-fried-rice.webp",
 "Mongolian Fried Rice": "img/dishes/efc-mongolian-fried-rice.webp",
 "Mix Rice": "img/dishes/efc-mix-rice.webp",
 "Egg Rice": "img/dishes/efc-egg-rice.webp",
 "Veg Rice": "img/dishes/efc-veg-rice.webp",
 "Chicken Noodles": "img/dishes/efc-chicken-noodles.webp",
 "Mix Noodles": "img/dishes/efc-mix-noodles.webp",
 "Beef Noodles": "img/dishes/efc-beef-noodles.webp",
 "Egg Noodles": "img/dishes/efc-egg-noodles.webp",
 "Veg Noodles": "img/dishes/efc-veg-noodles.webp",
 "EFC Water Bottle": "img/dishes/efc-efc-water-bottle.webp",
 "EFC Soft Drink": "img/dishes/efc-efc-soft-drink.webp",
 "EFC Nestea Tea & Nescafe Coffee": "img/dishes/efc-efc-nestea-tea-nescafe-coffee.webp",
 "Masala Tea": "img/dishes/efc-masala-tea.webp",
 "Fresh Juice": "img/dishes/efc-fresh-juice.webp",
 "EFC Ice Corn": "img/dishes/efc-efc-ice-corn.webp",
 "EFC Ice Cream Two Scoop": "img/dishes/efc-efc-ice-cream-two-scoop.webp",
 "EFC Ice Cream Two Scoop with Topping": "img/dishes/efc-efc-ice-cream-two-scoop-with-topping.webp",
 "Fruit Salad with Ice Cream": "img/dishes/efc-fruit-salad-with-ice-cream.webp"
}

MEAL = "Meal = with fries & a drink."

MENU = [
    ("Burgers", "🍔", [
        ("Veg Burger", MEAL, [("Regular", 550), ("Meals", 1500)], False, True),
        ("Spicy Burger", MEAL, [("Regular", 570), ("Meals", 1520)], False, True),
        ("Egg Burger", MEAL, [("Regular", 550), ("Meals", 1500)], False, True),
        ("Fish Burger", MEAL, [("Regular", 550), ("Meals", 1500)], False, True),
        ("Chicken Burger", MEAL, [("Regular", 570), ("Meals", 1520)], False, True),
        ("Chicken Burger Large", MEAL, [("Regular", 700), ("Meals", 1620)], False, True),
        ("Hot & Crispy Chicken Burger", "Our best combo. " + MEAL, [("Regular", 830), ("Meals", 1760)], True, True),
        ("Grilled Chicken Burger", MEAL, [("Regular", 740), ("Meals", 1680)], False, True),
        ("Grilled Beef Burger", MEAL, [("Regular", 830), ("Meals", 1750)], False, True),
        ("Zinger Burger", MEAL, [("Regular", 850), ("Meals", 1750)], False, True),
        ("Double Delight Burger", MEAL, [("Regular", 850), ("Meals", 1800)], False, True),
        ("Prawn Burger", "Our best combo. " + MEAL, [("Regular", 850), ("Meals", 1750)], True, True),
    ]),
    ("Chicken", "🍗", [
        ("Tender Chicken", MEAL,
         [("2 pcs", 900), ("4 pcs", 1790), ("6 pcs", 2700), ("8 pcs", 3580),
          ("2 pcs Meal", 1840), ("4 pcs Meal", 2680), ("6 pcs Meal", 3600), ("8 pcs Meal", 4500)], False, True),
        ("Hot Wings", MEAL,
         [("4 pcs", 780), ("6 pcs", 1170), ("8 pcs", 1550), ("12 pcs", 2320),
          ("4 pcs Meal", 1700), ("6 pcs Meal", 2100), ("8 pcs Meal", 2480), ("12 pcs Meal", 3270)], False, True),
        ("Family Pack", "Bucket of chicken to share. Meal = with fries & drinks.", [("Regular", 4480), ("Meals", 5500)], False, True),
    ]),
    ("Soup", "🍲", [
        ("Soup", "", [("Chicken", 350), ("Beef", 450), ("Veg", 300)], False, True),
    ]),
    ("Snacks & Sides", "🍟", [
        ("EFC Fish Roll (5 pcs)", "", [("Regular", 400)], False, True),
        ("Mini Kivis (6 pcs)", MEAL, [("Regular", 490), ("Meals", 1450)], False, True),
        ("Crispy Nuggets (6 pcs)", MEAL, [("Regular", 490), ("Meals", 1450)], False, True),
        ("French Fries", "", [("Medium", 680), ("Large", 780)], False, True),
    ]),
    ("Shawarma", "🌯", [
        ("Beef Shawarma", MEAL, [("Regular", 750), ("Meals", 1680)], False, True),
        ("Chicken Shawarma", "Our best combo. " + MEAL, [("Regular", 650), ("Meals", 1560)], True, True),
    ]),
    ("Submarines", "🥖", [
        ("Chicken Submarine", MEAL, [("Regular", 650), ("Meals", 1560)], False, True),
        ("Chicken Submarine Large", MEAL, [("Regular", 850), ("Meals", 1780)], False, True),
        ("Beef Submarine", MEAL, [("Regular", 750), ("Meals", 1680)], False, True),
        ("Beef Submarine Large", MEAL, [("Regular", 1000), ("Meals", 1900)], False, True),
    ]),
    ("Fried Rice", "🍚", [
        ("Chicken Basmati Fried Rice", "", [("1 portion", 800), ("Full", 1100)], False, True),
        ("Beef Basmati Fried Rice", "", [("1 portion", 980), ("Full", 1200)], False, True),
        ("Mongolian Fried Rice", "", [("1 portion", 1000), ("Full", 1280)], False, True),
        ("Mix Rice", "", [("1 portion", 1050), ("Full", 1300)], False, True),
        ("Egg Rice", "", [("1 portion", 700), ("Full", 900)], False, True),
        ("Veg Rice", "", [("1 portion", 650), ("Full", 850)], False, True),
    ]),
    ("Noodles", "🍜", [
        ("Chicken Noodles", "", [("1 portion", 650), ("Full", 900)], False, True),
        ("Mix Noodles", "", [("1 portion", 950), ("Full", 1200)], False, True),
        ("Beef Noodles", "", [("1 portion", 750), ("Full", 1300)], False, True),
        ("Egg Noodles", "", [("1 portion", 600)], False, True),
        ("Veg Noodles", "", [("1 portion", 600)], False, True),
    ]),
    ("Beverages", "🥤", [
        ("EFC Water Bottle", "", [("500 ml", 70), ("1.5 L", 130)], False, True),
        ("EFC Soft Drink", "", [("Glass", 300)], False, True),
        ("EFC Nestea Tea & Nescafe Coffee", "", [("Cup", 130)], False, True),
        ("Masala Tea", "", [("Cup", 130)], False, True),
        # Printed menu shows juices but no price: hidden until a price is set in Admin.
        ("Fresh Juice", "Price not on the printed menu. Set prices, then tick 'Available'.", [("Glass", 0)], False, False),
    ]),
    ("Ice Cream & Desserts", "🍨", [
        ("EFC Ice Corn", "", [("Regular", 180)], False, True),
        ("EFC Ice Cream Two Scoop", "", [("Regular", 350)], False, True),
        ("EFC Ice Cream Two Scoop with Topping", "", [("Regular", 480)], False, True),
        ("Fruit Salad with Ice Cream", "", [("Regular", 500)], False, True),
    ]),
]


def load_menu(db, Category, MenuItem, ItemPrice, replace=False):
    """Insert the menu. With replace=True existing categories/items are removed first."""
    if replace:
        MenuItem.query.delete()
        Category.query.delete()
        db.session.flush()
    count = 0
    for order, (cname, icon, items) in enumerate(MENU):
        cat = Category.query.filter_by(name=cname).first() or Category(name=cname, icon=icon, sort_order=order)
        db.session.add(cat)
        for name, desc, prices, featured, available in items:
            existing = next((i for i in cat.items if i.name == name), None)
            if existing:
                if not existing.image and name in DISH_IMAGES:  # attach photos to older menus
                    existing.image = DISH_IMAGES[name]
                    count += 1
                continue
            item = MenuItem(
                name=name, description=desc, is_featured=featured, is_available=available,
                image=DISH_IMAGES.get(name),
                price=min(p for _, p in prices),
            )
            item.prices = [ItemPrice(label=l, price=p, sort_order=i) for i, (l, p) in enumerate(prices)]
            cat.items.append(item)
            count += 1
    db.session.commit()
    return count
