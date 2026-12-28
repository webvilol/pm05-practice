# Чек-лист оптимизаций и анимаций (М3)

## БД
- [x] Индексы под сценарии: `user_id`, `course_id`, `status`, `created_at DESC`
- [x] `UNIQUE(login)`, `UNIQUE(title)`, `UNIQUE(user_id, course_id, start_date)`
- [x] CHECK-ограничения на форматы/статусы/оплату/роль
- [x] Миграция `db/migrations/001_init.sql`
- [x] История статусов `status_history`

## Backend
- [x] `try/except UniqueViolation` в `auth.py` (дубль логина)
- [x] `try/except UniqueViolation` в `student.py` (дубль заявки)
- [x] AJAX-проверка логина `/api/check-login` (debounce 300 мс)
- [x] Защита маршрутов `login_required(role=...)`
- [ ] Пул соединений в `db.py` (опционально)

## Frontend
- [x] Адаптив 390×844 (media queries 480/768)
- [x] Слайдер: 4 слайда, автопрокрутка 3 с, кнопки, точки, свайп, пауза при hover
- [x] Тосты (flash → JS)
- [x] `:focus-visible` для доступности
- [x] Контрастные статусы
- [x] `aria-live` для подсказки логина, `aria-label` у кнопок слайдера
- [x] Микроанимации: hover кнопок, подсветка строк, плавный фокус, fadeIn
- [x] `prefers-reduced-motion` — отключение анимаций

## Изображения
- [x] Оптимизация слайдов (до/после) — см. `docs/ui-guide.md`

## Код
- [x] Единый стиль, комментарии, README
- [x] Репозиторий VCS, коммиты `start/finish` по модулям