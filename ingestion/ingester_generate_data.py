from faker import Faker
import json
import uuid
import random
from datetime import datetime

faker = Faker()

def generate_user(n=50):
    return[{
        "user_id": str(uuid.uuid4()),
        "name": faker.name(),
        "email": faker.email(),
        "city": faker.city(),
        "created_at": faker.iso8601()
    } for _ in range(n)]

def generate_product(n=20):
    categories = ["Electronics", "Fashion", "Books", "Home"]
    return[{
        "product_id": str(uuid.uuid4()),
        "category": random.choice(categories),
        "price": round(random.uniform(200, 5000), 2)
    } for _ in range(n)]

def generate_sales(user, products, n=100):
    sales=[]
    for _ in range (n):
        user = random.choice(user)
        product = random.choice(products)
        qty = random.randint(1, 3)
        sales.append({
            "transaction_id": str(uuid.uuid4()),
            "user_id": user["user_id"],
            "product_id": product["product_id"],
            "quantity": qty,
            "total_amount": round(product["price"]*qty, 2),
            "event_time": faker.iso8601()
        })
        return sales
    
if __name__=="__main__":
    user = generate_user()
    product = generate_product()
    sales = generate_sales(user, product)

    with open(f"D:/Advanced Data Engineering Project/ecommerce-project/data/users.json", "w") as f:
        json.dump(user, f)

    with open(f"D:/Advanced Data Engineering Project/ecommerce-project/data/products.json", "w") as f:
        json.dump(product, f)
    
    with open(f"D:/Advanced Data Engineering Project/ecommerce-project/data/sales.json", "w") as f:
        json.dump(sales, f)
    


