
from pathlib import Path


ROOT = (
    Path(__file__).resolve().parent
    / "sample_repos"
    / "ecommerce_project"
)

ROOT.mkdir(parents=True, exist_ok=True)


files = {

    "database.py": '''
def get_user(user_id):
    return {"id": user_id, "active": True}


def get_product(product_id):
    return {
        "id": product_id,
        "price": 500,
        "stock": 10
    }


def save_order(order):
    return {"status": "saved", **order}
''',

    "auth.py": '''
from database import get_user


def authenticate(user_id):
    user = get_user(user_id)
    return user["active"]
''',

    "inventory.py": '''
from database import get_product


def check_stock(product_id, quantity):
    product = get_product(product_id)
    return product["stock"] >= quantity
''',

    "payment.py": '''
def process_payment(amount):
    return {
        "amount": amount,
        "status": "success"
    }
''',

    "notification.py": '''
def send_confirmation(user_id, order):
    return f"Order confirmed for user {user_id}"
''',

    "cart.py": '''
from database import get_product
from inventory import check_stock


def calculate_total(product_id, quantity):
    if not check_stock(product_id, quantity):
        raise ValueError("Insufficient stock")

    product = get_product(product_id)

    return product["price"] * quantity
''',

    "orders.py": '''
from auth import authenticate
from cart import calculate_total
from payment import process_payment
from database import save_order
from notification import send_confirmation


def place_order(user_id, product_id, quantity):

    if not authenticate(user_id):
        raise ValueError("Unauthorized user")

    total = calculate_total(
        product_id, quantity
    )

    payment = process_payment(total)

    order = save_order({
        "user_id": user_id,
        "product_id": product_id,
        "quantity": quantity,
        "total": total,
        "payment": payment
    })

    send_confirmation(user_id, order)

    return order
''',

    "main.py": '''
from orders import place_order


def main():
    return place_order(1, 101, 2)


if __name__ == "__main__":
    print(main())
'''
}


for filename, content in files.items():

    path = ROOT / filename

    if path.exists():

        print(f"Skipped existing file: {filename}")

        continue

    path.write_text(
        content.strip() + "\n",
        encoding="utf-8"
    )

    print(f"Created: {filename}")


print("\nE-commerce repository ready!")
