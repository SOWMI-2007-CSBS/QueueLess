
from database import get_connection, create_table

create_table()

conn = get_connection()

count = conn.execute(
    "SELECT COUNT(*) FROM queue"
).fetchone()[0]

if count == 0:
    customers = [
        ("Anu", 1, "Waiting"),
        ("Priya", 2, "Waiting"),
        ("Kaviya", 3, "Waiting"),
        ("Sowmi", 4, "Waiting"),
        ("Divya", 5, "Waiting")
    ]

    conn.executemany(
        "INSERT INTO queue (name, token, status) VALUES (?, ?, ?)",
        customers
    )

    conn.commit()
    print("Sample customer data inserted successfully!")
else:
    print("Database already contains customer data.")

conn.close()
