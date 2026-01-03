from fastapi import FastAPI, Form, UploadFile, File, HTTPException
from typing import Optional
from uuid import uuid4
import os

app = FastAPI(title="Simple Social Media API")

# In-memory data stores
users = set()
posts = []

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)



# USER ROUTES

@app.post("/users/")
def register_user(username: str):
    if username in users:
        raise HTTPException(status_code=400, detail="User already exists")
    users.add(username)
    return {"message": "User registered successfully", "username": username}


# POST ROUTES

@app.post("/posts/")
async def create_post(
    username: str = Form(...),
    title: str = Form(...),
    content: str = Form(...),
    image: Optional[UploadFile] = File(None),
):
    if username not in users:
        raise HTTPException(status_code=404, detail="User not found")

    image_path = None
    if image:
        filename = f"{uuid4()}_{image.filename}"
        image_path = os.path.join(UPLOAD_DIR, filename)
        with open(image_path, "wb") as f:
            f.write(await image.read())

    post = {
        "id": len(posts) + 1,
        "username": username,
        "title": title,
        "content": content,
        "image": image_path,
        "likes": 0,
    }

    posts.append(post)
    return post


@app.get("/posts/")
def list_posts():
    return posts


@app.get("/users/{username}/posts")
def user_posts(username: str):
    return [post for post in posts if post["username"] == username]


@app.post("/posts/{post_id}/like")
def like_post(post_id: int):
    for post in posts:
        if post["id"] == post_id:
            post["likes"] += 1
            return {"message": "Post liked", "likes": post["likes"]}

    raise HTTPException(status_code=404, detail="Post not found")
