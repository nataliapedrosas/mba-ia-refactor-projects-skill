const sqlite3 = require('sqlite3').verbose();
const { run } = require('./sqlite');
const { hashPassword } = require('../utils/password');

function createDatabase() {
    return new sqlite3.Database(':memory:');
}

async function initializeDatabase(db) {
    await run(db, 'PRAGMA foreign_keys = ON');
    await run(db, 'CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, pass TEXT)');
    await run(db, 'CREATE TABLE courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER)');
    await run(db, 'CREATE TABLE enrollments (id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id) ON DELETE CASCADE, course_id INTEGER REFERENCES courses(id) ON DELETE CASCADE)');
    await run(db, 'CREATE TABLE payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER REFERENCES enrollments(id) ON DELETE CASCADE, amount REAL, status TEXT)');
    await run(db, 'CREATE TABLE audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME)');

    await run(db, 'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [
        'Leonan', 'leonan@fullcycle.com.br', hashPassword('123'),
    ]);
    await run(db, "INSERT INTO courses (title, price, active) VALUES ('Clean Architecture', 997.00, 1), ('Docker', 497.00, 1)");
    await run(db, 'INSERT INTO enrollments (user_id, course_id) VALUES (1, 1)');
    await run(db, "INSERT INTO payments (enrollment_id, amount, status) VALUES (1, 997.00, 'PAID')");
}

module.exports = { createDatabase, initializeDatabase };
