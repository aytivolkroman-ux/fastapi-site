from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base
from .associations import product_category_association
from datetime import datetime, timezone

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    description = Column(Text)
    price = Column(Float, nullable=False)
    image_url = Column(String)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))
    owner_id = Column(Integer, ForeignKey("users.id"))
    main_category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)

    cart_items = relationship("CartItem", back_populates="product")
    owner = relationship("User", back_populates="products")
    main_category = relationship("Category")
    categories = relationship(
        "Category",
        secondary=product_category_association,
        back_populates="products"
    )
    order_items = relationship("OrderItem", back_populates="product")
    attribute_values = relationship("ProductAttributeValue", back_populates="product", cascade="all, delete-orphan")

    def __str__(self):
        return self.name
    