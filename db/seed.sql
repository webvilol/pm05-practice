-- Админ (хэш пароля заменить на реальный!)
INSERT INTO users (login, password_hash, full_name, phone, email, role)
VALUES ('admin', 'scrypt:32768:8:1$DdDNEGMmOTmZokgH$e22387d15da0605135f1199be8eb0d911a65d2e9a381c79d1f226261c16178204ce066c87b6abc119258c770feb7c6f36d18646a370c42242af3d3cbdfa9037e', 'Администратор', '+79990000000', 'admin@school.ru', 'admin');

-- Курсы
INSERT INTO courses (title, description, price, duration_hours) VALUES
('Экономика для начинающих', 'Базовый курс', 15000.00, 40),
('Финансовый анализ',        'Продвинутый курс', 25000.00, 60),
('Микроэкономика',           'Теория и практика', 18000.00, 48);