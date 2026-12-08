from database import get_product


def check_stock(product_id, quantity):
    product = get_product(product_id)
    return product["stock"] >= quantity
