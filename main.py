from typing import Annotated, Optional
from fastapi import Depends, FastAPI, HTTPException, Path, Query
from pydantic import BaseModel
from sqlalchemy import engine
from sqlmodel import SQLModel, Session, create_engine, select , Field 

class Blog(SQLModel , table = True):
    blog_id : Optional[int] = Field(default=None , primary_key = True )
    title : str = Field(max_length=200)
    description : str = Field(max_length=1000)

mysql_host = "localhost"
mysql_port = 3306
mysql_username = "your_username"
mysql_password = "your_password"
mysql_database = "Wiggle"

mysql_url =f"mysql+pymysql://{mysql_username}:{mysql_password}@{mysql_host}:{mysql_port}/{mysql_database}"

connect_args = { "charset": "utf8mb4"}
engine = create_engine(mysql_url , connect_args=connect_args , pool_pre_ping=True , pool_recycle=300)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine) # type: ignore

def get_session():
    with Session(engine) as session: # type: ignore
        yield session

SessionDep = Annotated[Session , Depends(get_session)]


app = FastAPI()

@app.on_event("startup")
def on_startup():
    create_db_and_tables()


@app.get("/")
async def main_page():
    return {"title":"this is the main main page "}

@app.get("/blogs")
async def get_blogs(session:SessionDep,
                    offset : int = 0,
                    limit : Annotated[int , Query(le=100)] = 100,
                    ):
    blogs = session.exec(select(Blog).offset(offset).limit(limit)).all()
    return blogs

@app.get("/blogs/{blog_id}")
async def get_specific_blog(blog_id : Annotated[int , Path(title="this is the id of blog searched")],
                            session : SessionDep):

    blog = session.get(Blog , blog_id)
    if not blog:
        raise HTTPException(status_code=404 , detail="blog not found")
    return blog

@app.post("/blogs")
async def make_blog(blog: Blog , session : SessionDep):
    session.add(blog)
    session.commit()
    session.refresh(blog)
    return blog

'''@app.put("/blogs/{blog_id}")
async def update_blog(blog_id : Annotated[int , Path(title="blog with this id will be updated")],
                      blog_obj : Blog,
                      session :SessionDep):
    
    for blog in blogs:
        if blog.blog_id == blog_id:
            blog.blog_id = blog_id
            blog.title = blog_obj.title
            blog.description = blog_obj.description
            return {"blog":blog}
    return {"message":"no blog found to edit"}'''

@app.delete("/blogs/{blog_id}")
async def delete_blog(blog_id : Annotated[int , Path(title="blog with this blog id will be deleted")],
                      session : SessionDep):
    blog = session.get(Blog , blog_id)
    if not blog:
        raise HTTPException(status_code=404 , detail="blog not found")
    session.delete(blog)
    session.commit()
    return {"ok":True}


