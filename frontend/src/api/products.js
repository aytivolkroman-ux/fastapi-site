export const getAllProducts = async () => {
    const response = await fetch('/api/products');
    if (!response.ok) throw new Error('Ошибка при загрузке товаров');
    return await response.json();
};


