# Python Full Stack Web Development - Task 4

## Role-Based Access Control, Admin Panel and REST API Using Flask

This project implements the requirements of Python Full Stack Web Development Task 4.

## Technologies

- Python 3
- Flask
- SQLite
- HTML
- CSS
- Bootstrap
- Flask Sessions
- Werkzeug Password Hashing
- REST API
- JSON

---

# Features

## Authentication

- User registration
- User login
- User logout
- Session-based authentication
- Password hashing

## Roles

The application has two roles:

- admin
- user

## Admin Permissions

Admin users can:

- View all users
- View all student records
- Add students
- Edit students
- Delete students
- Access the admin dashboard
- Use POST, PUT and DELETE APIs

## Normal User Permissions

Normal users can:

- Login
- Access dashboard
- View students
- Use GET API

Normal users cannot:

- Access admin dashboard
- Add students
- Edit students
- Delete students
- Use POST, PUT or DELETE APIs

---

# Database

## Users Table

```text
id
username
password
role