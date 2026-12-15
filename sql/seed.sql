-- vibration_isolator: начальные данные для ЧИСТОЙ базы.
-- Выполнить в Adminer → «SQL-команда» ПОСЛЕ  alembic upgrade head.
-- (Если база уже была заполнена раньше — ничего выполнять не нужно,
--  миграция 0003 сама перевела старые записи в новый формат.)

-- Пользователь-создатель (id = 1): moderator@vibration.ru / пароль 123.
-- Именно он зафиксирован константой в функции-singleton ЛР-3.
INSERT INTO users (id, username, email, password_hash, name, role) VALUES
  (1, 'moderator@vibration.ru', 'moderator@vibration.ru',
   'pbkdf2_sha256$200000$4a624f9aa38994bc96d1c64dc90bdf36$a4c10cb73545ae7626a31c3673fed3e6d3795c77e91830dfe14e5f0f0cf333da',
   'Модератор', 'moderator');

-- Опубликованные виброизоляторы (created_at ставится по умолчанию, formed_at — дата публикации). В image / video хранятся ИМЕНА файлов в MinIO (бакет media).
INSERT INTO vibration_isolators (id, title, stiffness, freq, description, image, video, status, creator_id, formed_at) VALUES
  (1, 'Пружинный АР-120', 45, 4.2,
   'Пружинный виброизолятор для насосов и вентиляторов. Снижение вибрации до 85%. Нагрузка до 120 кг.',
   'vibro1.png', 'vibro1.mp4', 'published', 1, now()),
  (2, 'Резинометаллический РМ-80', 32, 6.8,
   'Для вентиляционных установок. Высокая демпфирующая способность. Нагрузка до 80 кг.',
   'vibro2.png', 'vibro2.mp4', 'published', 1, now()),
  (3, 'Пружинный ПВ-200', 78, 3.1,
   'Для тяжёлого оборудования. Нагрузка до 200 кг. Низкая собственная частота.',
   'vibro3.png', 'vibro3.mp4', 'published', 1, now()),
  (4, 'Резинометаллический РМ-150', 55, 5.0,
   'Универсальный. Нагрузка до 150 кг. Для компрессоров и насосов.',
   'vibro4.png', 'vibro4.mp4', 'published', 1, now()),
  (5, 'Пружинный АР-90', 28, 7.5,
   'Компактный, для малогабаритного оборудования. Нагрузка до 90 кг.',
   'vibro5.png', 'vibro5.mp4', 'published', 1, now());

-- Сдвигаем счётчики id, чтобы новые записи получали 6, 7, ...
SELECT setval('vibration_isolators_id_seq', (SELECT MAX(id) FROM vibration_isolators));
SELECT setval('users_id_seq', (SELECT MAX(id) FROM users));
