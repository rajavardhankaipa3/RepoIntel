from database import get_product
from inventory import check_stock


def calculate_total(product_id, quantity):
    if not check_stock(product_id, quantity):
        raise ValueError("Insufficient stock")

    product = get_product(product_id)

    return product["price"] * quantity
