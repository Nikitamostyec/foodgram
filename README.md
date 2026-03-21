## Локальный запуск (без Docker)

![Foodgram Workflow Status](https://github.com/mostyecnikita/foodgram/actions/workflows/workflow.yml/badge.svg)

**Только бэкенд (API + админка):**

1. Перейдите в каталог бэкенда:
   ```bash
   cd backend
   ```
2. Создайте виртуальное окружение и установите зависимости:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux/macOS:
   # source venv/bin/activate
   pip install -r requirements.txt
   ```
3. Применение миграций:
   ```bash
   python manage.py migrate
   ```
4. (По желанию) Создайте суперпользователя для входа в админку:
   ```bash
   python manage.py createsuperuser
   ```
5. Запуск сервера:
   ```bash
   python manage.py runserver
   ```

Без файла `.env` будет использоваться SQLite и ключ по умолчанию. Для отладки можно создать в `backend` файл `.env`:
```
DEBUG=True
SECRET_KEY=ваш-секретный-ключ
```

- API: http://127.0.0.1:8000/api/
- Документация API: http://127.0.0.1:8000/api/docs/ (если настроена)
- Админка: http://127.0.0.1:8000/admin/

---

## Запуск через Docker (полный стек)

Находясь в папке `infra`, выполните:
```bash
docker-compose -f docker-compose.production.yml up
```
При первом запуске будут загружены образы с Docker Hub. Контейнер frontend подготовит файлы для фронтенда и завершится.

- Фронтенд: http://localhost
- Спецификация API: http://localhost/api/docs/

**Локальная сборка образов (без Docker Hub):** в папке `infra` создайте файл `.env` с переменными для PostgreSQL и Django, затем выполните:
```bash
docker-compose -f docker-compose.dev.yml up --build
```
Пример переменных для `.env`: `DB_ENGINE=django.db.backends.postgresql`, `DB_NAME=postgres`, `POSTGRES_USER=postgres`, `POSTGRES_PASSWORD=postgres`, `DB_HOST=db`, `DB_PORT=5432`, `SECRET_KEY=любой-секретный-ключ`, `ALLOWED_HOSTS=localhost,127.0.0.1`.

# Автор
Мостынец Никита Витальевич
GitHub: mostyecnikita
Проект выполнен в рамках финального задания Яндекс.Практикума

