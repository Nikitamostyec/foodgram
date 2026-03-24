# Foodgram

![Foodgram Workflow Status](https://github.com/mostyecnikita/foodgram/actions/workflows/workflow.yml/badge.svg)

## Описание проекта

Foodgram — это онлайн-платформа для публикации кулинарных рецептов. Пользователи могут создавать свои рецепты, просматривать рецепты других авторов, добавлять понравившиеся блюда в избранное, формировать список покупок и скачивать его в виде текстового файла.

Проект включает:
- REST API для взаимодействия с фронтендом или мобильными приложениями
- Административную панель для управления контентом
- Полноценную систему аутентификации и авторизации пользователей

---

## Стек технологий

**Backend:**
- Python 3.11
- Django 4.2
- Django REST Framework (DRF)
- djoser (аутентификация)
- Simple JWT (токены доступа)
- PostgreSQL
- Gunicorn

**DevOps & инфраструктура:**
- Docker и Docker Compose
- Nginx (веб-сервер и прокси)
- GitHub Actions (CI/CD)
- Yandex Cloud (развертывание)

---

## Как развернуть проект

### Продакшн-сборка (с Docker)

1. **Клонировать репозиторий:**
   
bash
   git clone https://github.com/mostyecnikita/foodgram.git
   cd foodgram

1. Создать файл .env в корне проекта:
   
bash
   touch .env
  
2. Заполнить .env по примеру:
   
   POSTGRES_DB=foodgram
   POSTGRES_USER=foodgram_user
   POSTGRES_PASSWORD=your_secure_password
   DB_NAME=foodgram
   DB_HOST=db
   DB_PORT=5432
   SECRET_KEY=your_django_secret_key
   DEBUG=False
   ALLOWED_HOSTS=ваш-домен.ru 127.0.0.1 localhost
  
3. Запустить сборку и контейнеры:
   
bash
   docker-compose -f docker-compose.production.yml up -d --build
  
4. Применить миграции, собрать статику и создать суперпользователя:
   
bash
   docker-compose -f docker-compose.production.yml exec backend python manage.py migrate
   docker-compose -f docker-compose.production.yml exec backend python manage.py collectstatic --no-input
   docker-compose -f docker-compose.production.yml exec backend python manage.py createsuperuser
  
5. Загрузить ингредиенты (если требуется начальное наполнение):
   
bash
   docker-compose -f docker-compose.production.yml exec backend python manage.py load_ingredients
  

---
### Локальный запуск (без Docker, только бэкенд)

1. Перейти в каталог бэкенда:
   
bash
   cd backend
  
2. Создать и активировать виртуальное окружение:
   
bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux/macOS:
   source venv/bin/activate
  
3. Установить зависимости:
   
bash
   pip install -r requirements.txt
  
4. Создать файл .env в backend/ и заполнить:
   
   SECRET_KEY=your_secret_key
   DEBUG=True
   ALLOWED_HOSTS=127.0.0.1 localhost
  
5. Применить миграции:
   
bash
   python manage.py migrate
  
6. Запустить сервер разработки:
   
bash
   python manage.py runserver
  

API будет доступен по адресу: http://127.0.0.1:8000/api/
Админка: http://127.0.0.1:8000/admin/

После развертывания проекта документация доступна по адресу:

http://foodgrambu.ddns.net/api/docs/

В режиме локальной разработки:

http://127.0.0.1:8000/api/docs/

## Ссылки

· Деплой проекта: https://foodgrambu.ddns.net
· Репозиторий на GitHub: https://github.com/mostyecnikita/foodgram

## Автор

Никита Мостыка
GitHub: mostyecnikita

## Статус CI/CD

https://github.com/mostyecnikita/foodgram/actions/workflows/workflow.yml/badge.svg