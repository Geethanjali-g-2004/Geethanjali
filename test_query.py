"""Test the SQL query"""
import sqlite3

conn = sqlite3.connect('ecommerce.db')
cursor = conn.cursor()

# Read query from file
with open('queries.sql', 'r') as f:
    content = f.read()
    # Extract the main query (skip comments)
    lines = [line for line in content.split('\n') if line.strip() and not line.strip().startswith('--')]
    query = ' '.join(lines).replace(';', '')

query += " LIMIT 10;"

cursor.execute(query)
results = cursor.fetchall()

print("Query Results:")
print("=" * 90)
print(f"{'user_id':<10} {'user_name':<25} {'email':<35} {'total_amount_spent':>15}")
print("-" * 90)
for row in results:
    print(f"{row[0]:<10} {row[1]:<25} {row[2]:<35} ${row[3]:>14.2f}")

print(f"\nShowing {len(results)} of 50 users")
conn.close()
