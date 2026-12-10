"""Create the first administrator interactively. Run from backend: python create_admin.py"""
from getpass import getpass
from app.database import Base, engine, SessionLocal
from app.models import User
from app.security import hash_password
Base.metadata.create_all(bind=engine)
db = SessionLocal()
try:
    if db.query(User).filter(User.role == "admin").count():
        print("An administrator already exists.")
    else:
        name = input("Administrator name: ").strip()
        email = input("Administrator email: ").strip().lower()
        password = getpass("Password (10+ characters): ")
        if len(password) < 10: raise SystemExit("Password must contain at least 10 characters.")
        if not name or "@" not in email: raise SystemExit("Enter a valid name and email.")
        db.add(User(name=name, email=email, password_hash=hash_password(password), role="admin")); db.commit()
        print("Administrator created. Keep the credentials secure.")
finally: db.close()
