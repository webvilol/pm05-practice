-- ============================================================
-- Онлайн-школа экономики. Схема БД (М1)
-- СУБД: PostgreSQL 14+
-- ============================================================

BEGIN;

-- ---------- users ----------
CREATE TABLE users (
    id            BIGSERIAL PRIMARY KEY,
    login         VARCHAR(20)  NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name     VARCHAR(100) NOT NULL,
    phone         VARCHAR(20)  NOT NULL,
    email         VARCHAR(100) NOT NULL,
    role          VARCHAR(10)  NOT NULL DEFAULT 'student',
    created_at    TIMESTAMPTZ  NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_users_login UNIQUE (login),
    CONSTRAINT ck_users_login_len   CHECK (char_length(login) BETWEEN 4 AND 20),
    CONSTRAINT ck_users_login_chars CHECK (login ~ '^[A-Za-z0-9_]+$'),
    CONSTRAINT ck_users_full_name   CHECK (char_length(full_name) BETWEEN 2 AND 100),
    CONSTRAINT ck_users_phone       CHECK (phone ~ '^\+?[0-9]{10,11}$'),
    CONSTRAINT ck_users_email       CHECK (email ~ '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
    CONSTRAINT ck_users_role        CHECK (role IN ('student','admin'))
);

CREATE INDEX idx_users_email ON users (email);
CREATE INDEX idx_users_role  ON users (role);

-- ---------- courses ----------
CREATE TABLE courses (
    id             BIGSERIAL PRIMARY KEY,
    title          VARCHAR(150)  NOT NULL,
    description    TEXT,
    price          NUMERIC(10,2) NOT NULL,
    duration_hours INT           NOT NULL,
    is_active      BOOLEAN       NOT NULL DEFAULT TRUE,
    created_at     TIMESTAMPTZ   NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_courses_title UNIQUE (title),
    CONSTRAINT ck_courses_price    CHECK (price >= 0),
    CONSTRAINT ck_courses_duration CHECK (duration_hours > 0)
);

CREATE INDEX idx_courses_active ON courses (is_active);

-- ---------- requests ----------
CREATE TABLE requests (
    id             BIGSERIAL PRIMARY KEY,
    user_id        BIGINT       NOT NULL,
    course_id      BIGINT       NOT NULL,
    format         VARCHAR(10)  NOT NULL,
    start_date     DATE         NOT NULL,
    payment_method VARCHAR(15)  NOT NULL,
    comment        TEXT,
    status         VARCHAR(15)  NOT NULL DEFAULT 'new',
    created_at     TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at     TIMESTAMPTZ  NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_requests_user   FOREIGN KEY (user_id)   REFERENCES users(id)   ON DELETE CASCADE,
    CONSTRAINT fk_requests_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE RESTRICT,
    CONSTRAINT ck_requests_format  CHECK (format IN ('online','offline','hybrid')),
    CONSTRAINT ck_requests_payment CHECK (payment_method IN ('card','sbp','installment')),
    CONSTRAINT ck_requests_status  CHECK (status IN ('new','in_progress','enrolled','rejected')),
    CONSTRAINT ck_requests_comment CHECK (comment IS NULL OR char_length(comment) <= 500),
    CONSTRAINT uq_requests_user_course_date UNIQUE (user_id, course_id, start_date)
);

CREATE INDEX idx_requests_user    ON requests (user_id);
CREATE INDEX idx_requests_course  ON requests (course_id);
CREATE INDEX idx_requests_status  ON requests (status);
CREATE INDEX idx_requests_created ON requests (created_at DESC);

-- ---------- status_history (для М3) ----------
CREATE TABLE status_history (
    id          BIGSERIAL PRIMARY KEY,
    request_id  BIGINT      NOT NULL,
    old_status  VARCHAR(15),
    new_status  VARCHAR(15) NOT NULL,
    changed_by  BIGINT      NOT NULL,
    changed_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_sh_request FOREIGN KEY (request_id) REFERENCES requests(id) ON DELETE CASCADE,
    CONSTRAINT fk_sh_user    FOREIGN KEY (changed_by) REFERENCES users(id),
    CONSTRAINT ck_sh_new_status CHECK (new_status IN ('new','in_progress','enrolled','rejected')),
    CONSTRAINT ck_sh_old_status CHECK (old_status IS NULL OR old_status IN ('new','in_progress','enrolled','rejected'))
);

CREATE INDEX idx_sh_request ON status_history (request_id);
CREATE INDEX idx_sh_changed ON status_history (changed_at DESC);

COMMIT; 