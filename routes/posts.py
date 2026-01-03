from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Optional
from uuid import uuid4
import os
import shutil

from services.posts import (
   create_post,
   get_all_posts,
   get_all_post_by_user,
   like_post,
)


router = APIRouter(prefix="/posts", tags=["posts"])

UPLOAD_DIR = os.path.join("uploads", "images")
# Ensure upload dir exists. If a file exists at the path, rename it to preserve data and create the directory.
if os.path.exists(UPLOAD_DIR):
   if not os.path.isdir(UPLOAD_DIR):
      # find a safe new name for the existing file
      i = 0
      while True:
         backup_name = f"{UPLOAD_DIR}.old" if i == 0 else f"{UPLOAD_DIR}.old{i}"
         if not os.path.exists(backup_name):
            os.replace(UPLOAD_DIR, backup_name)
            break
         i += 1
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/")
def create_new_post(
   username: str = Form(...),
   title: str = Form(...),
   content: str = Form(...),
   image: Optional[UploadFile] = File(None),
):
   image_filename = None
   if image is not None and getattr(image, "filename", None):
      ext = os.path.splitext(image.filename)[1]
      image_filename = f"{uuid4().hex}{ext}"
      file_path = os.path.join(UPLOAD_DIR, image_filename)
      with open(file_path, "wb") as buffer:
         shutil.copyfileobj(image.file, buffer)

   post = create_post(username, title, content, image_filename)
   if post is None:
      raise HTTPException(status_code=400, detail="user does not exist")
   return post


@router.get("/")
def list_posts():
   return get_all_posts()


@router.get("/user/{username}/post")
def list_user_post(username: str):
   return get_all_post_by_user(username)


@router.post("/{post_id}/like")
def like(post_id: int):
   post = like_post(post_id)
   if not post:
      raise HTTPException(status_code=404, detail="post not found")
   return post