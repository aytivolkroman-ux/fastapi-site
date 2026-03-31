import { useEffect, useState } from 'react';
import { getAllProducts } from '../../api/products';
import Card from '../components/ProductCard';

export default function ProductList() {
    const [products, setProducts] = useState([]);

    useEffect(() => {
        getAllProducts()
            .then(data => {
                setProducts(data.products);
            })
            .catch(err => console.error(err));
    }, []);

    // Логика для постраничного отображения
    const [currentPage, setCurrentPage] = useState(1);
    const itemsPerPage = 32;
    const lastItemIndex = currentPage * itemsPerPage;
    const firstItemIndex = lastItemIndex - itemsPerPage;
    const totalPages = Math.ceil(products.length / itemsPerPage);

    const currentItems = products.slice(firstItemIndex, lastItemIndex);

    if (products.length === 0) {
        return (
            <div className="flex flex-col items-center justify-center min-h-[400px] text-center p-4">
                <div className="text-6xl mb-4">📦</div>
                <h2 className="text-2xl font-bold opacity-50">Продукты не найдены</h2>
                <p className="text-base-content/60 mt-2">Попробуйте зайти позже или изменить параметры поиска</p>
                <button
                    onClick={() => window.location.reload()}
                    className="btn btn-outline btn-primary mt-6"
                >
                    Обновить страницу
                </button>
            </div>
        );
    }

    return (
        <>
            <div className="bg-base-200 min-h-screen p-4 sm:p-8">
                <div className="max-w-[1126px] mx-auto">

                    <h1 className="text-2xl font-bold mb-8 uppercase tracking-wider text-base-content">
                        Каталог товаров
                    </h1>

                    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4">
                        {currentItems.map((item) => (
                            <Card key={item.id} data={item} />
                        ))}
                    </div>

                </div>
            </div>

            <div className="flex justify-center mt-10">
                <div className="join">
                    {/* Кнопка "Назад" */}
                    <button
                        className="join-item btn btn-outline"
                        onClick={() => setCurrentPage(prev => Math.max(prev - 1, 1))}
                        disabled={currentPage === 1}
                    >
                        «
                    </button>

                    {/* Номера страниц */}
                    {totalPages > 0 && [...Array(totalPages)].map((_, index) => (
                        <button
                            key={index}
                            className={`join-item btn ${currentPage === index + 1 ? 'btn-active' : ''}`}
                            onClick={() => setCurrentPage(index + 1)}
                        >
                            {index + 1}
                        </button>
                    ))}

                    {/* Кнопка "Вперед" */}
                    <button
                        className="join-item btn btn-outline"
                        onClick={() => setCurrentPage(prev => Math.min(prev + 1, totalPages))}
                        disabled={currentPage === totalPages}
                    >
                        »
                    </button>
                </div>
            </div>
        </>
    );
}
