from fastapi import FastAPI
from routes import users, posts
import logging

# configure basic logging
logging.basicConfig(level=logging.INFO)

# use keyword argument `title` instead of passing a positional string
app = FastAPI(title="main social media filed API")

app.include_router(users.router)
app.include_router(posts.router)

from services.db import engine, Base


@app.on_event("startup")
def on_startup():
	# attempt to create DB tables if they don't exist; log and continue on error
	try:
		Base.metadata.create_all(bind=engine)
		logging.info("Database tables created or already exist.")
	except Exception as e:
		logging.error(f"Failed to create database tables on startup: {e}")
		# do not re-raise so the app can still start for debugging / partial functionality