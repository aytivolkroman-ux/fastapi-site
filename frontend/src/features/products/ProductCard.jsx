import React from 'react';

export default function ProductCard({ product }) {
    if (!product) return (
        <div className="flex justify-center items-center min-h-[60vh]">
            <span className="loading loading-spinner loading-lg text-primary"></span>
        </div>
    );

    // Функция-заглушка для кнопок "Изменить"
    const handleEdit = (field) => {
        console.log(`Редактируем поле: ${field}`);
        // Здесь в будущем будет вызов модалки или переход в режим инпута
    };

    return (
        <div className="flex justify-center items-center p-4 md:p-10">
            {/* Основной контейнер с ограничением ширины для фокуса */}
            <div className="bg-base-100 shadow-2xl rounded-3xl overflow-hidden max-w-5xl w-full flex flex-col md:flex-row border border-base-200">

                {/* Левая часть: Изображение */}
                <div className="md:w-1/2 relative bg-base-200 group">
                    <img
                        src={product.image_url}
                        alt={product.name}
                        className="w-full h-full object-cover min-h-[300px] max-h-[600px]"
                    />
                    <button
                        onClick={() => handleEdit('image_url')}
                        className="absolute top-4 right-4 btn btn-circle btn-sm btn-glass opacity-0 group-hover:opacity-100 transition-opacity"
                    >
                        ✎
                    </button>
                </div>

                {/* Правая часть: Информация и управление */}
                <div className="md:w-1/2 p-8 flex flex-col gap-6">

                    {/* Заголовок / Название */}
                    <div className="relative group">
                        <h1 className="text-3xl font-black uppercase tracking-tighter pr-10">
                            {product.name}
                        </h1>
                        <button
                            onClick={() => handleEdit('name')}
                            className="absolute top-0 right-0 btn btn-ghost btn-xs opacity-0 group-hover:opacity-100 text-primary"
                        >
                            Изменить
                        </button>
                    </div>

                    <div className="divider my-0"></div>

                    {/* Цена */}
                    <div className="flex items-center justify-between group">
                        <div>
                            <p className="text-xs uppercase opacity-50 font-bold">Цена</p>
                            <p className="text-4xl font-mono font-bold text-primary">
                                {Number(product.price).toLocaleString()} ₽
                            </p>
                        </div>
                        <button
                            onClick={() => handleEdit('price')}
                            className="btn btn-outline btn-sm opacity-0 group-hover:opacity-100"
                        >
                            Изменить
                        </button>
                    </div>

                    {/* Описание */}
                    <div className="relative group bg-base-200/50 p-4 rounded-xl border border-dashed border-base-300">
                        <p className="text-xs uppercase opacity-50 font-bold mb-2">Описание товара</p>
                        <p className="text-sm leading-relaxed italic text-base-content/80">
                            {product.description || "Описание отсутствует..."}
                        </p>
                        <button
                            onClick={() => handleEdit('description')}
                            className="absolute top-2 right-2 btn btn-ghost btn-xs opacity-0 group-hover:opacity-100 text-primary"
                        >
                            Изменить
                        </button>
                    </div>

                    {/* Категория (визуально, без редактирования ID) */}
                    <div className="flex items-center gap-2">
                        <span className="badge badge-primary badge-lg py-4 px-6 font-bold uppercase tracking-widest text-[10px]">
                            {product.category?.name || "Без категории"}
                        </span>
                    </div>

                    {/* Нижняя панель управления */}
                    <div className="mt-auto flex gap-4">
                        <button className="btn btn-primary flex-1 shadow-lg shadow-primary/20">
                            Добавить в корзину
                        </button>
                        <button className="btn btn-square btn-outline border-base-300">
                            <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" /></svg>
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
}