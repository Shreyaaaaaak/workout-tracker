from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from dotenv import load_dotenv
import pymysql
import os

pymysql.install_as_MySQLdb()

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
SSL_CA = os.getenv("SSL_CA")

# Remove ssl-mode from URL if present — pymysql doesn't support it as a URL param
if DATABASE_URL and "ssl-mode" in DATABASE_URL:
    DATABASE_URL = DATABASE_URL.split("?")[0]

connect_args = {}
if SSL_CA and os.path.exists(SSL_CA):
    connect_args["ssl_ca"] = SSL_CA

engine = create_engine(DATABASE_URL, connect_args=connect_args)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()