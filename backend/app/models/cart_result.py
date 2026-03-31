from enum import Enum, auto


class CartResult(Enum):
    """Результаты операций с корзиной для явной обработки ошибок"""
    SUCCESS = auto()
    INVALID_AUTHENTICATION_PARAMS = auto()  # Нет user_id и session_id
    CART_NOT_FOUND = auto()  # Корзина не найдена/не создана
    PRODUCT_NOT_FOUND = auto()  # Продукт не найден
    ITEM_NOT_FOUND = auto()  # Элемент корзины не найден
