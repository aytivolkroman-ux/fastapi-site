import React from 'react';

export default function Card({ data, className = "", children }) {
    if (!data) return null;

    return (
        <div className={`card bg-base-100 shadow-sm border border-base-200 hover:shadow-md transition-all h-full ${className}`}>
            {data.image_url && (
                <figure className="px-3 pt-3">
                    <img
                        src={data.image_url}
                        alt={data.name}
                        className="rounded-xl h-48 w-full object-cover bg-base-200"
                    />
                </figure>
            )}

            <div className="card-body p-4 flex flex-col">
                <div className="flex justify-between items-start gap-2">
                    <h2 className="card-title text-sm leading-tight line-clamp-2 min-h-[2.5rem]">
                        {data.name}
                    </h2>
                    <div className="badge badge-ghost text-[10px] whitespace-nowrap">
                        {data.category.name}
                    </div>
                </div>

                <div className="flex-grow">
                    {children}
                </div>

                <div className="card-actions justify-between items-center mt-4">
                    <div className="flex flex-col">
                        <span className="text-xs text-base-content/50 line-through">
                        </span>
                        <span className="text-lg font-bold text-primary">
                            {Number(data.price).toLocaleString()} ₽
                        </span>
                    </div>
                    <button className="btn btn-primary btn-sm px-5">Купить</button>
                </div>
            </div>
        </div>
    );
}