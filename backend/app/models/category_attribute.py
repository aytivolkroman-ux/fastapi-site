from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base


class CategoryAttribute(Base):
    """Шаблоны характеристик для категорий"""
    __tablename__ = "category_attributes"
    
    id = Column(Integer, primary_key=True)
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)
    attribute_type = Column(String, nullable=False)
    is_required = Column(Boolean, default=False)
    
    category = relationship("Category", back_populates="attributes")
    product_values = relationship("ProductAttributeValue", back_populates="attribute_definition", cascade="all, delete-orphan")

    def __str__(self):
        return f"{self.name} ({self.attribute_type})"


class ProductAttributeValue(Base):
    """Значения параметров для конкретных товаров"""
    __tablename__ = "product_attribute_values"
    
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    attribute_id = Column(Integer, ForeignKey("category_attributes.id", ondelete="CASCADE"), nullable=False)
    value = Column(String, nullable=False)
    
    product = relationship("Product", back_populates="attribute_values")
    attribute_definition = relationship("CategoryAttribute", back_populates="product_values")

    def __str__(self):
        return f"{self.attribute_definition.name}: {self.value}"
