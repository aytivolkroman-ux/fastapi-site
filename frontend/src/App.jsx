import React, { useState, useEffect } from 'react';
import Card from './components/ProductCard';
import Header from './components/Header.jsx';

const products = [
    // ТЕСТОВЫЕ КАРТОЧКИ С ДЛИННЫМИ ДАННЫМИ
    {
        id: 1,
        name: "Игровой монитор UltraWide Super-Mega-Deluxe Edition 8K Ultra HD с поддержкой квантовых точек и встроенным кофейным аппаратом модели 2026 года",
        price: "1 500 900 000 000 000 000 000 000 000 000 000 000 000 999 999 999",
        image_url: "https://placehold.co/400x400?text=Ultra+Monitor",
        category: { name: "Космические технологии и сверхдлинные названия категорий" }
    },
    {
        id: 2,
        name: "Мышь",
        price: "99",
        image_url: "https://placehold.co/400x400?text=Cheap+Mouse",
        category: { name: "Бюджет" }
    },
    // ГЕНЕРИРУЕМ ОСТАЛЬНЫЕ 98 ТОВАРОВ
    ...Array.from({ length: 98 }, (_, i) => ({
        id: i + 3,
        name: `Товар # ${i + 3}: ${["Ноутбук", "Смартфон", "Кабель", "Микрофон", "Лампа"][i % 5]}`,
        price: (Math.floor(Math.random() * 50000) + 500).toLocaleString(),
        image_url: `https://placehold.co/400x400?text=Product+${i + 3}`,
        category: { name: ["Электроника", "Офис", "Гаджеты", "Дом"][i % 4] }
    }))
];

export default function App() {
    const [products, setProducts] = useState([]);
    // Логика для постраничного отображения
    const [currentPage, setCurrentPage] = useState(1);
    const itemsPerPage = 32;
    const lastItemIndex = currentPage * itemsPerPage;
    const firstItemIndex = lastItemIndex - itemsPerPage;
    const totalPages = Math.ceil(products.length / itemsPerPage);

    const currentItems = products.slice(firstItemIndex, lastItemIndex);


    return (
        <Header />

    );
}

