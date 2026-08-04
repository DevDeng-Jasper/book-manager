from datetime import datetime
from pydantic import BaseModel, Field


class BookBase(BaseModel):
    """图书基础字段"""
    title: str = Field(..., min_length=1, max_length=200)
    author: str = Field(..., min_length=1, max_length=100)
    isbn: str = Field(..., min_length=1, max_length=20)


class BookCreate(BookBase):
    """创建图书请求"""
    pass


class BookUpdate(BaseModel):
    """更新图书请求（所有字段可选）"""
    title: str | None = Field(None, min_length=1, max_length=200)
    author: str | None = Field(None, min_length=1, max_length=100)
    isbn: str | None = Field(None, min_length=1, max_length=20)


class BookResponse(BookBase):
    """图书响应"""
    id: int
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class BookListResponse(BaseModel):
    """图书列表分页响应"""
    items: list[BookResponse]
    total: int
