# Итоговый проект маркетплейс "MEGANO"
## Описание проекта
Интернет-магазин с современным API. 
Проект демонстрирует полный цикл разработки e-commerce приложения: каталог товаров, корзина, оформление заказов,
пользовательские профили, отзывы и акции.

## 🚀 Основные возможности

- ✅ **Аутентификация** (регистрация, вход/выход)
- ✅ **Каталог товаров** с фильтрацией, сортировкой и пагинацией
- ✅ **Система тегов и категорий** (иерархические категории)
- ✅ **Корзина** с динамическим подсчётом количества
- ✅ **Оформление заказов** с сохранением цены на момент покупки
- ✅ **Управление профилем** (аватар, контакты, пароль)
- ✅ **Отзывы и рейтинги** товаров
- ✅ **Акции и распродажи** с ограничением по датам
- ✅ **Swagger/OpenAPI** документация

## 🛠 Технологии

Backend:
- Django 5.x + Django REST Framework
- SQLiteDRF 
- Spectacular (OpenAPI/Swagger)

## Требования
Для установки и запуска проекта, необходим Python 3.10+, pip, git.

## Использование
Чтобы установить данный проект, необходимо выполнить следующие команды:

### 1. Клонирование и установка:
``` python
git clone https://gitlab.skillbox.ru/aleksandr_marchenko_6/python_django_diploma
cd python_django_diploma
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate     # Windows

pip install -r requirements.txt
```

### 2. Миграции базы данных

```bash
python manage.py migrate
```

### 3. Импорт данных
```bash
python manage.py loaddata fixtures/shop.json
```

### 4. Создание суперпользователя
```bash
python manage.py createsuperuser
```

### 5. Запуск сервера
```bash
python manage.py runserver
```


## 📋 Основные эндпоинты

| Метод | Эндпоинт | Описание |
|-------|----------|----------|
| `POST` | `/api/sign-up` | Регистрация |
| `POST` | `/api/sign-in` | Вход |
| `GET` | `/api/catalog/` | Каталог товаров |
| `GET` | `/api/basket` | Корзина |
| `POST` | `/api/orders` | Создать заказ |
| `GET` | `/api/profile` | Профиль |
| `GET` | `/api/sales` | Акции |


## To do
- [x] Добавить крутое README
- [ ] Всё переписать

## Команда проекта
- Александр Марченко - Backend разработчик
