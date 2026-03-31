from sqladmin import ModelView
from .models.user import User
from .models.category import Category
from .models.product import Product

class UserAdmin(ModelView, model=User):
    name = "Пользователь"
    name_plural = "Пользователи"
    icon = "fa-solid fa-user"
    
    column_list = [User.id, User.username, User.email, User.is_admin]
    column_searchable_list = [User.username, User.email]
    form_columns = [User.username, User.email, User.is_admin]
    form_excluded_columns = [User.hashed_password]

class CategoryAdmin(ModelView, model=Category):
    name = "Категория"
    name_plural = "Категории"
    icon = "fa-solid fa-folder"
    
    column_list = [Category.id, Category.name, Category.slug, Category.parent_id]
    column_sortable_list = [Category.id]
    form_columns = [Category.name, Category.slug, Category.parent_id]

class ProductAdmin(ModelView, model=Product):
    name = "Продукт"
    name_plural = "Продукты"
    icon = "fa-solid fa-folder"

    column_list = [Product.id, Product.name, Product.description, Product.created_at, Product.categories]
    column_sortable_list = [Product.id, Product.name, "categories.name"]
    form_collims = [Product.id, Product.name, Product.categories]


