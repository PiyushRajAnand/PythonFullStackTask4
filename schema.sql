-- schema.sql
-- Run automatically by app.py on first launch (init_db()).

DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS students;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,          -- hashed with werkzeug.security
    role TEXT NOT NULL DEFAULT 'user' -- 'admin' or 'user'
);

CREATE TABLE students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    course TEXT NOT NULL
);
