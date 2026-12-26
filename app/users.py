
from app.auth import hash_password

users = {
    "admin": {
        "username": "admin",
        "full_name": "IT Administrator",
        "department": "IT Support",
        "hashed_password": hash_password("Admin@123")
    },
    "employee": {
        "username": "employee",
        "full_name": "Demo Employee",
        "department": "Operations",
        "hashed_password": hash_password("Employee@123")
    }
}
