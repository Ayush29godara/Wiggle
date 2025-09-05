from typing import Annotated
from fastapi import FastAPI, Path
from pydantic import BaseModel
import mysql.connector as mysql

app = FastAPI()

class Blog(BaseModel):
    blog_id : int
    title : str
    description : str

blogs = []

@app.get("/")
async def main_page():
    return {"title":"this is the main main page "}

@app.get("/blogs")
async def get_blogs():
    return {"blogs":blogs}

@app.get("/blogs/{blog_id}")
async def get_specific_blog(blog_id : Annotated[int , Path(title="this is the id of blog searched")]):
    for blog in blogs:
        if blog.blog_id == blog_id:
            return blog
    return {"message":"wrong blog id"}

@app.post("/blogs")
async def make_blog(blog: Blog):
    blogs.append(blog)
    return {"message":"blog is posted"}

@app.put("/blogs/{blog_id}")
async def update_blog(blog_id : Annotated[int , Path(title="blog with this id will be updated")],
                      blog_obj : Blog):
    for blog in blogs:
        if blog.blog_id == blog_id:
            blog.blog_id = blog_id
            blog.title = blog_obj.title
            blog.description = blog_obj.description
            return {"blog":blog}
    return {"message":"no blog found to edit"}

@app.delete("/blogs/{blog_id}")
async def delete_blog(blog_id : Annotated[int , Path(title="blog with this blog id will be deleted")]):
    for blog in blogs:
        if blog.blog_id == blog_id:
            blogs.remove(blog)
            return {"message":"blog is removed"}
    return {"message":"blog with blog id not found"}


