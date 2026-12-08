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
