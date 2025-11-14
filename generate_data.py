"""
E-commerce Data Generation Script
Generates synthetic e-commerce data using Faker library
Creates 5 CSV files: users, products, orders, order_items, and payments
"""

import csv
import random
from datetime import datetime, timedelta
from faker import Faker

# Initialize Faker
fake = Faker()
Faker.seed(42)  # For reproducibility
random.seed(42)

# Configuration
NUM_USERS = 50
NUM_PRODUCTS = 50
NUM_ORDERS = 50
OUTPUT_DIR = 'data'

# Product categories
CATEGORIES = [
    'Electronics', 'Clothing', 'Home & Garden', 'Books', 'Sports & Outdoors',
    'Toys & Games', 'Health & Beauty', 'Automotive', 'Food & Beverages', 'Pet Supplies'
]

# Order statuses
ORDER_STATUSES = ['pending', 'processing', 'shipped', 'delivered', 'cancelled']

# Payment methods
PAYMENT_METHODS = ['Credit Card', 'Debit Card', 'PayPal', 'Bank Transfer', 'Cash on Delivery']

# Payment statuses
PAYMENT_STATUSES = ['completed', 'pending', 'failed', 'refunded']


def generate_users(num_users):
    """Generate users.csv with user information"""
    users = []
    user_ids = []
    
    print(f"Generating {num_users} users...")
    for i in range(1, num_users + 1):
        user_id = i
        user_ids.append(user_id)
        users.append({
            'user_id': user_id,
            'first_name': fake.first_name(),
            'last_name': fake.last_name(),
            'email': fake.unique.email(),
            'phone': fake.phone_number(),
            'address': fake.street_address(),
            'city': fake.city(),
            'state': fake.state(),
            'zipcode': fake.zipcode(),
            'country': fake.country(),
            'created_at': fake.date_time_between(start_date='-2y', end_date='now').isoformat()
        })
    
    # Write to CSV
    with open(f'{OUTPUT_DIR}/users.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=users[0].keys())
        writer.writeheader()
        writer.writerows(users)
    
    print(f"[OK] Generated users.csv with {len(users)} users")
    return user_ids


def generate_products(num_products):
    """Generate products.csv with product information"""
    products = []
    product_ids = []
    
    print(f"Generating {num_products} products...")
    for i in range(1, num_products + 1):
        product_id = i
        product_ids.append(product_id)
        category = random.choice(CATEGORIES)
        price = round(random.uniform(9.99, 999.99), 2)
        
        products.append({
            'product_id': product_id,
            'name': fake.catch_phrase() + ' ' + category,
            'description': fake.text(max_nb_chars=200),
            'category': category,
            'price': price,
            'stock_quantity': random.randint(0, 500),
            'brand': fake.company(),
            'created_at': fake.date_time_between(start_date='-1y', end_date='now').isoformat()
        })
    
    # Write to CSV
    with open(f'{OUTPUT_DIR}/products.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=products[0].keys())
        writer.writeheader()
        writer.writerows(products)
    
    print(f"[OK] Generated products.csv with {len(products)} products")
    return product_ids


def generate_orders(num_orders, user_ids):
    """Generate orders.csv with order information"""
    orders = []
    order_ids = []
    
    print(f"Generating {num_orders} orders...")
    for i in range(1, num_orders + 1):
        order_id = i
        order_ids.append(order_id)
        user_id = random.choice(user_ids)
        order_date = fake.date_time_between(start_date='-1y', end_date='now')
        status = random.choice(ORDER_STATUSES)
        
        # Generate a realistic total amount
        total_amount = round(random.uniform(19.99, 1999.99), 2)
        
        orders.append({
            'order_id': order_id,
            'user_id': user_id,
            'order_date': order_date.isoformat(),
            'status': status,
            'total_amount': total_amount,
            'shipping_address': fake.street_address(),
            'shipping_city': fake.city(),
            'shipping_state': fake.state(),
            'shipping_zipcode': fake.zipcode()
        })
    
    # Write to CSV
    with open(f'{OUTPUT_DIR}/orders.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=orders[0].keys())
        writer.writeheader()
        writer.writerows(orders)
    
    print(f"[OK] Generated orders.csv with {len(orders)} orders")
    return order_ids, orders


def generate_order_items(order_ids, product_ids, orders):
    """Generate order_items.csv linking orders to products"""
    order_items = []
    order_item_id = 1
    
    print(f"Generating order items...")
    
    # Create a dictionary to track order totals for validation
    order_totals = {}
    
    for order_id in order_ids:
        # Each order can have 1-5 items
        num_items = random.randint(1, 5)
        order = next(o for o in orders if o['order_id'] == order_id)
        
        for _ in range(num_items):
            product_id = random.choice(product_ids)
            quantity = random.randint(1, 5)
            
            # Get product price (simplified - in real scenario, would look up from products)
            # Using a random price for now, but maintaining consistency
            price = round(random.uniform(9.99, 299.99), 2)
            subtotal = round(price * quantity, 2)
            
            order_items.append({
                'order_item_id': order_item_id,
                'order_id': order_id,
                'product_id': product_id,
                'quantity': quantity,
                'price': price,
                'subtotal': subtotal
            })
            
            # Track order totals
            if order_id not in order_totals:
                order_totals[order_id] = 0
            order_totals[order_id] += subtotal
            
            order_item_id += 1
    
    # Write to CSV
    with open(f'{OUTPUT_DIR}/order_items.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=order_items[0].keys())
        writer.writeheader()
        writer.writerows(order_items)
    
    print(f"[OK] Generated order_items.csv with {len(order_items)} order items")
    return order_items


def generate_payments(order_ids, orders):
    """Generate payments.csv with payment information"""
    payments = []
    payment_id = 1
    
    print(f"Generating payments...")
    
    for order_id in order_ids:
        order = next(o for o in orders if o['order_id'] == order_id)
        order_date = datetime.fromisoformat(order['order_date'])
        
        # Most orders have one payment, but some might have multiple (partial payments, refunds)
        num_payments = random.choices([1, 2], weights=[90, 10])[0]
        
        remaining_amount = order['total_amount']
        
        for _ in range(num_payments):
            payment_method = random.choice(PAYMENT_METHODS)
            
            if num_payments == 1:
                amount = remaining_amount
            else:
                # Partial payment
                amount = round(random.uniform(remaining_amount * 0.3, remaining_amount), 2)
                remaining_amount -= amount
            
            # Payment date is usually on or after order date
            payment_date = fake.date_time_between(
                start_date=order_date,
                end_date=order_date + timedelta(days=7)
            )
            
            # Payment status logic
            if order['status'] == 'cancelled':
                status = random.choice(['refunded', 'failed'])
            elif order['status'] in ['delivered', 'shipped']:
                status = 'completed'
            else:
                status = random.choice(['completed', 'pending'])
            
            payments.append({
                'payment_id': payment_id,
                'order_id': order_id,
                'payment_method': payment_method,
                'amount': amount,
                'payment_date': payment_date.isoformat(),
                'status': status,
                'transaction_id': fake.uuid4()
            })
            
            payment_id += 1
    
    # Write to CSV
    with open(f'{OUTPUT_DIR}/payments.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=payments[0].keys())
        writer.writeheader()
        writer.writerows(payments)
    
    print(f"[OK] Generated payments.csv with {len(payments)} payments")


def main():
    """Main function to generate all CSV files"""
    print("=" * 60)
    print("E-commerce Data Generation")
    print("=" * 60)
    print()
    
    # Generate all data files
    user_ids = generate_users(NUM_USERS)
    product_ids = generate_products(NUM_PRODUCTS)
    order_ids, orders = generate_orders(NUM_ORDERS, user_ids)
    order_items = generate_order_items(order_ids, product_ids, orders)
    generate_payments(order_ids, orders)
    
    print()
    print("=" * 60)
    print("Data generation complete!")
    print("=" * 60)
    print(f"\nGenerated files in '{OUTPUT_DIR}/' directory:")
    print("  - users.csv")
    print("  - products.csv")
    print("  - orders.csv")
    print("  - order_items.csv")
    print("  - payments.csv")
    print()


if __name__ == '__main__':
    main()

