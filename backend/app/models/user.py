from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from ..database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=False, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)

    
    is_seller = Column(Boolean, default=False)
    is_admin = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)

    cart = relationship("Cart", back_populates="owner", uselist=False)
    categories = relationship("Category", back_populates="owner")
    products = relationship("Product", back_populates="owner")
    orders = relationship("Order", back_populates="user")

    def __repr__(self):
        return (self.username, self.email)

        