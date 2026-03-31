from sqlalchemy.ext.asyncio import AsyncSession
from ..repositories.product_repository import ProductRepository
from ..repositories.category_repository import CategoryRepository
from ..repositories.category_attribute_repository import CategoryAttributeRepository
from ..schemas.product import ProductResponse, ProductListResponse, ProductCreate, ProductUpdate
from fastapi import HTTPException, status


class ProductService:
    def __init__(self, db: AsyncSession):
        self.product_repository = ProductRepository(db)
        self.category_repository = CategoryRepository(db)
        self.attribute_repository = CategoryAttributeRepository(db)


    async def get_product_by_id(self, product_id: int) -> ProductResponse:
        product = await self.product_repository.get_by_id(product_id)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Товар с ID {product_id} не найден"
            )
        return ProductResponse.model_validate(product)


    async def get_all_products(self, limit: int = 100, offset: int = 0) -> ProductListResponse:
        products = await self.product_repository.get_all(limit=limit, offset=offset)
        total = await self.product_repository.count()
        products_response = [ProductResponse.model_validate(prod) for prod in products]
        return ProductListResponse(products=products_response, total=total)


    async def get_products_by_categories(self, category_ids: list[int]) -> ProductListResponse:
        categories = await self.category_repository.get_multiple_by_ids(category_ids)
        if len(categories) != len(category_ids):
            not_found_ids = set(category_ids) - set(cat.id for cat in categories)
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Категории с ID {', '.join(map(str, not_found_ids))} не найдены"
            )
        products = await self.product_repository.get_by_categories(category_ids)
        total = await self.product_repository.count(category_ids=category_ids)
        products_response = [ProductResponse.model_validate(prod) for prod in products]
        return ProductListResponse(products=products_response, total=total)


    async def get_multiple_by_ids(self, ids: list[int]) -> ProductListResponse:
        products = await self.product_repository.get_multiple_by_ids(ids)
        found_ids = {p.id for p in products}
        not_found_ids = [id for id in ids if id not in found_ids]
        if not_found_ids:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Товары с ID {', '.join(map(str, not_found_ids))} не найдены"
            )

        products_response = [ProductResponse.model_validate(prod) for prod in products]
        return ProductListResponse(products=products_response, total=len(products_response))
        

    async def create_product(self, product_data: ProductCreate, owner_id: int) -> ProductResponse:
        """Создает товар с полной валидацией категорий и атрибутов"""
        if not product_data.category_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Необходимо указать хотя бы одну категорию"
            )
        
        all_categories = await self.product_repository.get_full_category_chains_up(product_data.category_ids)
        
        found_ids = {c.id for c in all_categories}
        missing_ids = set(product_data.category_ids) - found_ids
        if missing_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Категории с ID {', '.join(map(str, missing_ids))} не существуют"
            )
        
        if product_data.main_category_id not in found_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Главная категория с ID {product_data.main_category_id} не найдена в списке категорий"
            )
        
        # Валидация обязательных атрибутов по всем категориям
        if product_data.attribute_values:
            await self._validate_required_attributes(
                product_data.category_ids, 
                product_data.attribute_values
            )
        
        # Создаем продукт с валидированными категориями
        product = await self.product_repository.create(
            product_data, 
            owner_id, 
            all_categories=all_categories
        )
        
        if not product:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Не удалось создать товар"
            )
        
        return ProductResponse.model_validate(product)
        
        
    async def _validate_required_attributes(self, category_ids: list[int], attribute_values: list[dict]) -> None:
        """Проверяет что заполнены все обязательные атрибуты для всей цепочки категорий"""
        if not category_ids or not attribute_values:
            return
        
        all_required_attrs = []
        all_valid_attr_ids = set()
        
        for cat_id in category_ids:
            all_required_attrs.extend(await self.attribute_repository.get_required_by_category(cat_id))
            all_valid_attr_ids.update(
                attr.id for attr in await self.attribute_repository.get_by_category(cat_id)
            )
        
        # Проверяем обязательные атрибуты
        if all_required_attrs:
            provided_attr_ids = {av["attribute_id"] for av in attribute_values}
            missing_required = [attr.name for attr in all_required_attrs if attr.id not in provided_attr_ids]
            
            if missing_required:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Не заполнены обязательные атрибуты: {', '.join(set(missing_required))}"
                )
        
        # Проверяем что все предоставленные attribute_id существуют
        invalid_attrs = [av["attribute_id"] for av in attribute_values if av["attribute_id"] not in all_valid_attr_ids]
        
        if invalid_attrs:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Атрибуты с ID {', '.join(map(str, invalid_attrs))} не принадлежат указанным категориям"
            )


    async def update_product(self, product_id: int, product_data: ProductUpdate, owner_id: int) -> ProductResponse:
        """Обновляет товар с проверкой прав доступа"""
        existing = await self.product_repository.get_by_id(product_id)
        if not existing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Товар с ID {product_id} не найден"
            )
        
        # Проверка владельца
        if existing.owner_id != owner_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Нет прав для редактирования этого товара"
            )
        
        # Проверка категорий если обновляются
        if product_data.category_ids:
            categories = await self.category_repository.get_multiple_by_ids(product_data.category_ids)
            if len(categories) != len(product_data.category_ids):
                found_ids = {c.id for c in categories}
                not_found_ids = [id for id in product_data.category_ids if id not in found_ids]
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Категории с ID {', '.join(map(str, not_found_ids))} не существуют"
                )
        
        # Валидация обязательных атрибутов по всем категориям
        if product_data.attribute_values is not None:
            cat_ids = product_data.category_ids or existing.categories
            await self._validate_required_attributes(
                cat_ids, 
                product_data.attribute_values
            )
        
        result = await self.product_repository.update(product_id, product_data)
        if not result:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Не удалось обновить товар"
            )
        
        return ProductResponse.model_validate(result)


    async def delete_product(self, product_id: int, owner_id: int) -> bool:
        """Удаляет товар с проверкой прав доступа"""
        existing = await self.product_repository.get_by_id(product_id)
        if not existing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Товар с ID {product_id} не найден"
            )
        
        # Проверка владельца
        if existing.owner_id != owner_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Нет прав для удаления этого товара"
            )
        
        success = await self.product_repository.delete(product_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Не удалось удалить товар"
            )
        
        return True
