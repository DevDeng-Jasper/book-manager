from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import engine, get_db, Base
from models import Book
from schemas import BookCreate, BookUpdate, BookResponse, BookListResponse

# 建表（生产环境应用 Alembic 管理迁移）
Base.metadata.create_all(bind=engine)

app = FastAPI(title="图书管理系统 API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/books", response_model=BookListResponse)
def list_books(
    q: str = Query("", description="按书名关键字搜索"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页条数"),
    db: Session = Depends(get_db),
):
    """获取图书列表，支持按书名搜索和分页"""
    query = db.query(Book)
    if q:
        query = query.filter(Book.title.like(f"%{q}%"))
    total = query.count()
    items = (
        query.order_by(Book.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return BookListResponse(items=items, total=total)


@app.get("/api/books/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    """获取单本图书详情"""
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="图书不存在")
    return book


@app.post("/api/books", response_model=BookResponse, status_code=201)
def create_book(data: BookCreate, db: Session = Depends(get_db)):
    """新增图书"""
    existing = db.query(Book).filter(Book.isbn == data.isbn).first()
    if existing:
        raise HTTPException(status_code=400, detail="ISBN 已存在")
    book = Book(**data.model_dump())
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


@app.put("/api/books/{book_id}", response_model=BookResponse)
def update_book(book_id: int, data: BookUpdate, db: Session = Depends(get_db)):
    """更新图书信息"""
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="图书不存在")

    update_data = data.model_dump(exclude_unset=True)
    if "isbn" in update_data:
        existing = (
            db.query(Book)
            .filter(Book.isbn == update_data["isbn"], Book.id != book_id)
            .first()
        )
        if existing:
            raise HTTPException(status_code=400, detail="ISBN 已被其他图书使用")

    for key, value in update_data.items():
        setattr(book, key, value)
    db.commit()
    db.refresh(book)
    return book


@app.delete("/api/books/{book_id}", status_code=204)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    """删除图书"""
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="图书不存在")
    db.delete(book)
    db.commit()


@app.patch("/api/books/{book_id}/toggle-status", response_model=BookResponse)
def toggle_book_status(book_id: int, db: Session = Depends(get_db)):
    """切换图书借阅状态"""
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="图书不存在")
    book.status = "borrowed" if book.status == "available" else "available"
    db.commit()
    db.refresh(book)
    return book
