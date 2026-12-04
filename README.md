# EventMaster

Веб-приложение для планирования мероприятий.

EventMaster позволяет пользователям находить мероприятия, просматривать информацию о них, регистрироваться на события и управлять своими регистрациями.

## Возможности

- Просмотр списка мероприятий.
- Поиск и просмотр информации о мероприятиях.
- Регистрация и авторизация пользователей.
- Создание мероприятий.
- Регистрация на мероприятия через аккаунт.
- Просмотр зарегистрированных мероприятий в профиле.
- Отмена регистрации.
- Управление собственными мероприятиями.

## Технологии

| Компонент | Технология |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, Tailwind CSS, JavaScript |
| База данных | Firebase Firestore |
| Авторизация | Firebase Authentication |
| Контейнеризация | Docker |
| CI/CD | GitHub Actions |

## Структура проекта

```text
EventMaster/
├── app.py
├── models.py
├── routes/
├── templates/
├── static/
├── utils/
├── docs/
│   └── audit/
├── .github/
│   └── workflows/
├── Dockerfile
├── .dockerignore
├── requirements.txt
├── package.json
└── README.md
```

## Запуск локально

### 1. Клонирование

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/EventMaster.git
cd EventMaster
```

### 2. Создание виртуального окружения

Windows:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Установка зависимостей

```powershell
pip install -r requirements.txt
```

Если проект использует Node.js для сборки Tailwind CSS:

```powershell
npm install
```

### 4. Настройка Firebase

Создай проект в Firebase Console:

https://console.firebase.google.com/

Настрой Firestore Database и Firebase Authentication.

Добавь необходимые конфигурационные данные в соответствии с настройками проекта.

Секретные ключи нельзя загружать в GitHub.

### 5. Запуск приложения

```powershell
python app.py
```

Приложение запускается на локальном адресе, указанном в настройках Flask.

## Запуск через Docker

Для сборки Docker-образа:

```bash
docker build -t eventmaster .
```

Полный запуск приложения вместе с Nginx выполняется через отдельный репозиторий:

https://github.com/YOUR_GITHUB_USERNAME/EventMaster-deploy

## CI/CD

В проекте используется GitHub Actions.

При отправке изменений в ветку `main` запускается workflow `Notify deploy repository`.

Он отправляет уведомление в репозиторий EventMaster-deploy, где запускается сборка и публикация Docker-образа.

## Документация

Документация по развёртыванию находится в репозитории:

[EventMaster-deploy](https://github.com/YOUR_GITHUB_USERNAME/EventMaster-deploy)

Результаты SEO-аудита и проверки производительности находятся в `docs/audit/`.

## Автор

Гудков Пётр Андреевич

Учебный проект.
