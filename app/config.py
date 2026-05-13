import os

SECRET_KEY = os.environ.get("SECRET_KEY", "testflow-dev-secret-change-in-production")
REPORTS_DIR = os.environ.get("REPORTS_DIR", "")
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./testflow.db")
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

# Render free tier gives postgres:// URLs; SQLAlchemy needs postgresql://
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
