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
