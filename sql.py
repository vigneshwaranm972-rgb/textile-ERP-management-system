import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

print("SQLite Console (type 'exit' to quit)")

while True:
    query = input("sql>>> ").strip()

    if query.lower() == "exit":
        break

    try:
        
        cursor.execute(query)

        if query.lower().startswith("select"):
            rows = cursor.fetchall()

            if rows:
                for row in rows:
                    print(row)
            else:
                print("No records found.")

        else:
            conn.commit()
            print("Query executed successfully.")

    except Exception as e:
        print("Error:", e)

conn.close()
print("Database closed.")

"""import hashlib

def hash_password(password="asmath@2005"):
    return hashlib.sha256(password.encode()).hexdigest()

old = hash_password()

input_password = "asmath@2005"

input_hash = hash_password(input_password)

print(input_hash == old)"""