-- vibration_isolator: SELECT-запросы для скриншотов 11–13 ЛР-3 (Adminer → «SQL-команда»).

-- 11. Услуги: видно новый черновик/опубликованную запись, статус deleted у удалённой, имена файлов
SELECT id, title, stiffness, freq, image, video, status, creator_id, created_at, formed_at
FROM vibration_isolators
ORDER BY id;

-- 12. Лайки текущего пользователя (user_id = 1)
SELECT l.id, l.user_id, l.vibration_isolator_id, v.title
FROM likes l JOIN vibration_isolators v ON v.id = l.vibration_isolator_id
ORDER BY l.id;

-- 13. Пользователи: новый зарегистрированный (пароль хранится хешем)
SELECT id, email, name, role, left(password_hash, 30) AS password_hash
FROM users
ORDER BY id;
