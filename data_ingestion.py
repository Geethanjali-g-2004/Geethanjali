"""
E-commerce Data Ingestion Script
Creates SQLite database with proper schema and loads CSV data
"""

import sqlite3
import pandas as pd
import os
from datetime import datetime

# Configuration
DATABASE_NAME = 'ecommerce.db'
DATA_DIR = 'data'

# CSV files to load
CSV_FILES = {
    'users': 'users.csv',
    'products': 'products.csv',
    'orders': 'orders.csv',
    'order_items': 'order_items.csv',
    'payments': 'payments.csv'
}


def create_database_schema(conn):
    """Create database tables with proper primary and foreign keys"""
    cursor = conn.cursor()
    
    print("Creating database schema...")
    
    # Drop tables if they exist (in reverse order of dependencies)
    print("  Dropping existing tables if any...")
    cursor.execute("DROP TABLE IF EXISTS payments")
    cursor.execute("DROP TABLE IF EXISTS order_items")
    cursor.execute("DROP TABLE IF EXISTS orders")
    cursor.execute("DROP TABLE IF EXISTS products")
    cursor.execute("DROP TABLE IF EXISTS users")
    
    # Create users table
    print("  Creating users table...")
    cursor.execute("""
        CREATE TABLE users (
            user_id INTEGER PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT,
            address TEXT,
            city TEXT,
            state TEXT,
            zipcode TEXT,
            country TEXT,
            created_at TEXT
        )
    """)
    
    # Create products table
    print("  Creating products table...")
    cursor.execute("""
        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT,
            category TEXT,
            price REAL NOT NULL,
            stock_quantity INTEGER DEFAULT 0,
            brand TEXT,
            created_at TEXT
        )
    """)
    
    # Create orders table
    print("  Creating orders table...")
    cursor.execute("""
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            status TEXT NOT NULL,
            total_amount REAL NOT NULL,
            shipping_address TEXT,
            shipping_city TEXT,
            shipping_state TEXT,
            shipping_zipcode TEXT,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)
    
    # Create order_items table
    print("  Creating order_items table...")
    cursor.execute("""
        CREATE TABLE order_items (
            order_item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """)
    
    # Create payments table
    print("  Creating payments table...")
    cursor.execute("""
        CREATE TABLE payments (
            payment_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            payment_method TEXT NOT NULL,
            amount REAL NOT NULL,
            payment_date TEXT NOT NULL,
            status TEXT NOT NULL,
            transaction_id TEXT UNIQUE,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        )
    """)
    
    # Create indexes for better query performance
    print("  Creating indexes...")
    cursor.execute("CREATE INDEX idx_orders_user_id ON orders(user_id)")
    cursor.execute("CREATE INDEX idx_orders_status ON orders(status)")
    cursor.execute("CREATE INDEX idx_order_items_order_id ON order_items(order_id)")
    cursor.execute("CREATE INDEX idx_order_items_product_id ON order_items(product_id)")
    cursor.execute("CREATE INDEX idx_payments_order_id ON payments(order_id)")
    cursor.execute("CREATE INDEX idx_products_category ON products(category)")
    
    conn.commit()
    print("[OK] Database schema created successfully\n")


def load_csv_to_table(conn, table_name, csv_file):
    """Load CSV file into SQLite table using pandas"""
    csv_path = os.path.join(DATA_DIR, csv_file)
    
    if not os.path.exists(csv_path):
        print(f"  [ERROR] CSV file not found: {csv_path}")
        return False
    
    try:
        print(f"  Loading {csv_file} into {table_name} table...")
        
        # Read CSV file with pandas
        df = pd.read_csv(csv_path)
        
        # Convert datetime columns if they exist
        datetime_columns = ['created_at', 'order_date', 'payment_date']
        for col in datetime_columns:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce').dt.strftime('%Y-%m-%d %H:%M:%S')
        
        # Load data into SQLite table
        df.to_sql(table_name, conn, if_exists='append', index=False)
        
        # Get row count
        cursor = conn.cursor()
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        
        print(f"    [OK] Loaded {len(df)} rows into {table_name} (total: {count} rows)")
        return True
        
    except Exception as e:
        print(f"    [ERROR] Failed to load {csv_file}: {str(e)}")
        return False


def verify_data_integrity(conn):
    """Verify foreign key constraints and data integrity"""
    cursor = conn.cursor()
    
    print("\nVerifying data integrity...")
    
    # Check foreign key constraints
    try:
        # Enable foreign key constraints
        cursor.execute("PRAGMA foreign_keys = ON")
        
        # Check orders -> users
        cursor.execute("""
            SELECT COUNT(*) FROM orders o
            WHERE NOT EXISTS (SELECT 1 FROM users u WHERE u.user_id = o.user_id)
        """)
        orphan_orders = cursor.fetchone()[0]
        if orphan_orders > 0:
            print(f"  [WARNING] Found {orphan_orders} orders with invalid user_id")
        else:
            print("  [OK] All orders have valid user_id references")
        
        # Check order_items -> orders
        cursor.execute("""
            SELECT COUNT(*) FROM order_items oi
            WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.order_id = oi.order_id)
        """)
        orphan_items = cursor.fetchone()[0]
        if orphan_items > 0:
            print(f"  [WARNING] Found {orphan_items} order_items with invalid order_id")
        else:
            print("  [OK] All order_items have valid order_id references")
        
        # Check order_items -> products
        cursor.execute("""
            SELECT COUNT(*) FROM order_items oi
            WHERE NOT EXISTS (SELECT 1 FROM products p WHERE p.product_id = oi.product_id)
        """)
        orphan_products = cursor.fetchone()[0]
        if orphan_products > 0:
            print(f"  [WARNING] Found {orphan_products} order_items with invalid product_id")
        else:
            print("  [OK] All order_items have valid product_id references")
        
        # Check payments -> orders
        cursor.execute("""
            SELECT COUNT(*) FROM payments p
            WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.order_id = p.order_id)
        """)
        orphan_payments = cursor.fetchone()[0]
        if orphan_payments > 0:
            print(f"  [WARNING] Found {orphan_payments} payments with invalid order_id")
        else:
            print("  [OK] All payments have valid order_id references")
        
    except Exception as e:
        print(f"  [ERROR] Data integrity check failed: {str(e)}")


def display_table_summary(conn):
    """Display summary of all tables"""
    cursor = conn.cursor()
    
    print("\n" + "=" * 60)
    print("Database Summary")
    print("=" * 60)
    
    for table_name in ['users', 'products', 'orders', 'order_items', 'payments']:
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        print(f"  {table_name:15} : {count:>6} rows")
    
    print("=" * 60)


def main():
    """Main function to create database and load data"""
    print("=" * 60)
    print("E-commerce Data Ingestion")
    print("=" * 60)
    print()
    
    # Check if data directory exists
    if not os.path.exists(DATA_DIR):
        print(f"[ERROR] Data directory '{DATA_DIR}' not found!")
        return
    
    # Connect to SQLite database (creates if doesn't exist)
    print(f"Connecting to database: {DATABASE_NAME}")
    conn = sqlite3.connect(DATABASE_NAME)
    
    try:
        # Create database schema
        create_database_schema(conn)
        
        # Load data in the correct order (respecting foreign key dependencies)
        print("Loading CSV data into database...")
        print()
        
        # Load independent tables first
        load_csv_to_table(conn, 'users', CSV_FILES['users'])
        load_csv_to_table(conn, 'products', CSV_FILES['products'])
        
        # Load dependent tables
        load_csv_to_table(conn, 'orders', CSV_FILES['orders'])
        load_csv_to_table(conn, 'order_items', CSV_FILES['order_items'])
        load_csv_to_table(conn, 'payments', CSV_FILES['payments'])
        
        # Verify data integrity
        verify_data_integrity(conn)
        
        # Display summary
        display_table_summary(conn)
        
        print("\n[OK] Data ingestion completed successfully!")
        print(f"Database saved as: {DATABASE_NAME}")
        
    except Exception as e:
        print(f"\n[ERROR] An error occurred: {str(e)}")
        conn.rollback()
        
    finally:
        conn.close()


if __name__ == '__main__':
    main()

