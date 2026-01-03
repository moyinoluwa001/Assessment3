from schemas.posts import post
from typing import List, Optional
from typing import Dict

from .db import SessionLocal
from .models import Post, User

def create_post(username, title, content, image_filename=None) -> Optional[Dict]:
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == username).first()
        if not user:
            return None
        db_post = Post(user_id=user.id, title=title, content=content, image_filename=image_filename)
        db.add(db_post)
        db.commit()
        db.refresh(db_post)
        return {
            "id": db_post.id,
            "username": username,
            "title": db_post.title,
            "content": db_post.content,
            "image_filename": db_post.image_filename,
            "likes": db_post.likes,
        }
    finally:
        db.close()

def get_all_posts() -> List[Dict]:
    db = SessionLocal()
    try:
        posts = db.query(Post).all()
        result = []
        for p in posts:
            result.append({
                "id": p.id,
                "username": p.user.username if p.user else None,
                "title": p.title,
                "content": p.content,
                "image_filename": p.image_filename,
                "likes": p.likes,
            })
        return result
    finally:
        db.close()

def get_all_post_by_user(username: str) -> List[Dict]:
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == username).first()
        if not user:
            return []
        posts = db.query(Post).filter(Post.user_id == user.id).all()
        return [
            {
                "id": p.id,
                "username": username,
                "title": p.title,
                "content": p.content,
                "image_filename": p.image_filename,
                "likes": p.likes,
            }
            for p in posts
        ]
    finally:
        db.close()

def like_post(post_id: int) -> Optional[Dict]:
    db = SessionLocal()
    try:
        post = db.query(Post).filter(Post.id == post_id).first()
        if not post:
            return None
        post.likes = (post.likes or 0) + 1
        db.commit()
        db.refresh(post)
        return {
            "id": post.id,
            "username": post.user.username if post.user else None,
            "title": post.title,
            "content": post.content,
            "image_filename": post.image_filename,
            "likes": post.likes,
        }
    finally:
        db.close()