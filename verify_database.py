"""
Quick verification script to check database structure
"""

import sqlite3

conn = sqlite3.connect('ecommerce.db')
cursor = conn.cursor()

print("=" * 60)
print("Database Structure Verification")
print("=" * 60)

# List all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = cursor.fetchall()
print(f"\nTables in database: {[t[0] for t in tables]}")

# Show foreign keys for each table
print("\nForeign Key Relationships:")
print("-" * 60)

for table in ['orders', 'order_items', 'payments']:
    cursor.execute(f"PRAGMA foreign_key_list({table})")
    fks = cursor.fetchall()
    if fks:
        print(f"\n{table}:")
        for fk in fks:
            print(f"  {fk[3]} -> {fk[2]}.{fk[4]}")

# Show row counts
print("\n" + "=" * 60)
print("Row Counts:")
print("-" * 60)
for table in ['users', 'products', 'orders', 'order_items', 'payments']:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"  {table:15} : {count:>6} rows")

conn.close()
print("\n[OK] Database verification complete!")

