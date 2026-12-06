from app_model.db import connect_database
from app_model.users import get_all_users
from app_model.records import get_all_records

conn = connect_database()

try:
    users = get_all_users(conn)
    records = get_all_records(conn)

    print("USER TEST")
    print("Number of users:", len(users))

    print("\nRECORD TEST")
    print("Number of records:", len(records))

finally:
    conn.close()