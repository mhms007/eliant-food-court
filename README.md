# Eliant Food Court – Website + Admin Dashboard

Luxury-style with **real food photos cut out of your printed menu** (hero, every dish, category tiles, logo), mobile-first, animated and fast: no external fonts or libraries (about 35 KB of HTML/CSS/JS before images), images auto-compressed to WebP and lazy-loaded.

Flask · SQLAlchemy · **MySQL** (PyMySQL) · Jinja templates · no front-end build step.

## Features
**Public site:** animated hero · scrolling category marquee · today's offers with image + live countdown · animated counters · menu with search, sticky category tabs, "Order on WhatsApp" buttons · About · Contact · Reservation & catering requests · floating call / WhatsApp / back-to-top buttons · mobile slide-in menu. Respects "reduce motion".

**Admin dashboard (`/admin`):** secure login · stats & 7-day booking chart · manage categories · menu items (add / edit / delete, photo upload, several editable prices per dish such as Regular/Meals, show/hide, "featured") · **Price list** page to update every price in one go · **Special offers with a 1080 × 1080 image** (upload any photo: it is cropped to a square and compressed automatically; pick the days of the week and/or a date range, choose the items and offer prices; live offers show on the home page and `/offers` automatically) · bookings (status workflow) · customer messages · edit website details (phone, address, hours, Facebook, map) · change password.

Security: hashed passwords, CSRF protection on every form, honeypot spam field, upload type/size limits, admin pages are `noindex`.

## 1. Install
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then edit .env
```

## 2. Create the MySQL database
```sql
CREATE DATABASE eliant_food_court CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'eliant'@'localhost' IDENTIFIED BY 'your_mysql_password';
GRANT ALL PRIVILEGES ON eliant_food_court.* TO 'eliant'@'localhost';
FLUSH PRIVILEGES;
```
Put the same values in `.env` (`MYSQL_USER`, `MYSQL_PASSWORD`, …). Don't want the CLI? Import `schema.sql` in phpMyAdmin instead.

## 3. Create tables, admin user, sample menu
```bash
flask --app run init-db --seed
```
It prints the admin username/password (uses `ADMIN_USERNAME` / `ADMIN_PASSWORD` from `.env`, or generates a random one) and loads the full EFC menu (10 categories, 46 dishes) from `app/menu_data.py`.

**Already set up an earlier version?** Run `flask --app run import-menu --replace` to create the new price table and replace the old sample menu with the real one.

## 4. Run
```bash
flask --app run run --debug          # development → http://127.0.0.1:5000
gunicorn -w 3 -b 0.0.0.0:8000 "run:app"   # production (put Nginx in front, use HTTPS)
```
Admin login: `http://127.0.0.1:5000/admin`

## Photos
All 46 dishes ship with a real photo (`app/static/img/dishes`), plus hero/section images (`app/static/img/site`). Replace any dish photo in **Admin → Menu items → Edit**; your upload is cropped, compressed and used instead. Categories automatically show the photo of their first dish. An offer without its own poster uses the photo of its first linked dish.

## Upgrading an existing install
Copy the new files, `pip install -r requirements.txt` (adds Pillow, Flask-Compress, tzdata), then run `flask --app run init-db` once, then `flask --app run import-menu` to attach the dish photos to your existing menu (prices and edits are not touched). It adds any new tables and columns (e.g. `offers.image`); your data is kept.

## Useful commands
```bash
flask --app run create-admin NAME     # add an admin or reset a password
```

## Before going live
- Set a long random `SECRET_KEY` in `.env`.
- Open **Admin → Website details** (you can also upload an optional home-page banner photo) and enter the real phone, address, hours, WhatsApp and Google Maps embed URL.
- Serve over HTTPS; then add `SESSION_COOKIE_SECURE = True` in `config.py`.
- Back up the MySQL database and `app/static/uploads/` regularly.

## Project layout
```
run.py  config.py  schema.sql  requirements.txt
app/
  __init__.py   app factory, CLI (init-db, create-admin)
  models.py     User, Category, MenuItem, Message, Booking, Setting
  public.py     public routes      admin.py   dashboard routes
  templates/    public pages + templates/admin/
  static/       css, js, uploads/
```

## About Me

**Mohammed Soojath**
Full Stack Developer

- **Skills:** PHP, Python, Java, MySQL, AI coding
- **Email:** mohammedsoojath@gmail.com
