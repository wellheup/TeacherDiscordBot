import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()

# Fetch the DATABASE_URL environment variable
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
if not DATABASE_URL:
	raise RuntimeError(
		"DATABASE_URL is not set. Configure it in your host environment and restart with updated env vars."
	)

if DATABASE_URL.startswith("postgres://"):
	DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

# Create SQLAlchemy engine and handle potential connection issues
try:
	# Some managed Postgres providers may have an empty search_path; default to public.
	connect_args = {"options": f"-csearch_path={os.getenv('DB_SCHEMA', 'public')}"}
	engine = create_engine(DATABASE_URL, pool_pre_ping=True, connect_args=connect_args)
	SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
	Base = declarative_base()
except Exception as e:
	print(f"Failed to create SQLAlchemy engine: {e}")
	raise
