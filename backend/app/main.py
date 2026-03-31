from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .config import settings
from .database import init_db
from .routes import products_router, categories_router, cart_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(
    title=settings.app_name,      # Название API для документации
    debug=settings.debug,         # Режим отладки (подробные ошибки в ответе)
    docs_url='/api/docs',         # Путь к Swagger UI
    redoc_url='/api/redoc',       # Путь к ReDoc
    lifespan=lifespan,            # Управление жизненным циклом (запуск/стоп)
    # version="1.0.0",            # Версия вашего приложения
    # description="Описание API", # Подробное описание (Markdown)
    # openapi_url="/api/v1.json", # Смена пути к схеме спецификации
    # root_path="/api/v1",        # Базовый префикс при работе за прокси (Nginx)
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins, # Список доменов, которым разрешен доступ
    allow_credentials=True,              # Разрешить передачу Cookies и Auth-заголовков
    allow_methods=["*"],                 # Разрешенные HTTP-методы (GET, POST и т.д.)
    allow_headers=["*"],                 # Разрешенные HTTP-заголовки (Content-Type, Token)
    # max_age=600,                       # Время кэширования CORS-ответа браузером (в сек)
    # expose_headers=["X-Custom"],       # Заголовки, доступные клиентским скриптам
)

app.mount('/static', StaticFiles(directory=settings.static_dir), name='static')

app.include_router(products_router)
app.include_router(categories_router)
app.include_router(cart_router)

@app.get('/')
async def root():
    return {
        'message': 'Welcome to async fastapi shop API, have a great time',
        "docs": "api/docs",
    }

@app.get('/health')
async def health_check():
    return {'status': 'healthy'}
    