"""Pydantic 请求体模型。"""
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    code: str
    nickname: str = ""
    avatar_url: str = ""


class DescribeRequest(BaseModel):
    description: str = Field(..., min_length=2)


class FavoriteCreate(BaseModel):
    target_type: int = Field(..., ge=1, le=2)  # 1=物种 2=店铺宠物
    target_id: int


class RecognizeRequest(BaseModel):
    image_id: str = Field(
        ...,
        pattern=r"^[a-f0-9]{32}$",
        description="上传接口返回的图片 id（md5，32 位小写十六进制）",
    )
