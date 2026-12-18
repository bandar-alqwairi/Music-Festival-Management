22215156 Ibrahim Almualm
22207460 Mohammed Salmen
22215339 Abdulrahaman Bawaked 
# Music Festival and Concert Management System

CMPE344 Database Management Systems and Programming II - Term Project

Flask web application connected to a PostgreSQL database hosted on Supabase.
All database work is done with plain SQL queries using psycopg2 (no ORM).

## Features

- Login with bcrypt hashed passwords and four roles: admin, employee, technical_staff, customer
- Eight management screens with add, edit, delete and view: festivals, venues, artists, performances, ticket types, equipment, ticket sales, users
- Customer pages for buying tickets and viewing own purchases
- Reports page with seven SQL queries and two stored function reports
- PL/SQL tools page that calls the stored procedures
- Triggers that block overlapping performances, wrong times and overselling tickets

## Roles

| Role | Access |
|---|---|
| admin | everything, including users |
| employee | festivals, venues, artists, performances, tickets, equipment, reports |
| technical_staff | equipment and view of festivals, venues, artists, performances |
| customer | view festivals, performances, artists, buy tickets, own purchases |

## Database

Run `database/festival_db.sql` once in the Supabase SQL Editor.
Sample users all use the password `Pass@123`:
admin@festival.com, mohamed@festival.com, khaled@festival.com, omar@festival.com, layla@festival.com

## Run locally

1. Create a virtual environment and install packages: `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and fill in `DATABASE_URL` and `SECRET_KEY`
3. Start the app: `python app.py`
4. Open http://127.0.0.1:5000

## Deploy on Render

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Environment variables: `DATABASE_URL`, `SECRET_KEY`, `PYTHON_VERSION` = `3.12.3`


## Entity Relationship Diagram (ERD)

![ERD Diagram](ERD.png)
