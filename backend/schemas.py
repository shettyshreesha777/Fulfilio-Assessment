from pydantic import BaseModel, HttpUrl, Field
from typing import Optional

class ProductBase(BaseModel):
    sku: str = Field(..., max_length=128)
    name: str
    description: Optional[str] = None
    price: Optional[float] = 0.0
    active: Optional[bool] = True

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str]
    description: Optional[str]
    price: Optional[float]
    active: Optional[bool]

class ProductResponse(ProductBase):
    id: int
    class Config:
        orm_mode = True

class WebhookBase(BaseModel):
    url: HttpUrl
    event_type: str
    enabled: Optional[bool] = True

class WebhookCreate(WebhookBase):
    pass

class WebhookResponse(WebhookBase):
    id: int
    class Config:
        orm_mode = True
