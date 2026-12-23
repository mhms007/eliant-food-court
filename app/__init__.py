import os
import secrets
from datetime import datetime

import click
from flask import Flask
from flask_wtf.csrf import CSRFProtect

from config import Config

from .menu_data import load_menu
from .images import img_url
from .models import (Category, ItemPrice, MenuItem, User, db, ensure_schema,
                     get_settings, offers_running)

csrf = CSRFProtect()

def create_app(config_class=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    csrf.init_app(app)
    try:  # gzip responses when Flask-Compress is installed
        from flask_compress import Compress

        Compress(app)
    except ImportError:
        pass

    from .admin import bp as admin_bp
    from .public import bp as public_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.context_processor
    def inject_globals():
        try:
            site = get_settings()
            todays_offers = offers_running()
        except Exception:  # DB not initialised yet
            site, todays_offers = {}, []
        offer_item_ids = {i.menu_item_id for o in todays_offers for i in o.items if i.menu_item_id}
        return {
            "site": site,
            "currency": app.config["CURRENCY"],
            "now_year": datetime.now().year,
            "todays_offers": todays_offers,
            "offer_item_ids": offer_item_ids,
        }

    def asset(filename):
        """static URL with a version stamp so long-cached files refresh on change."""
        try:
            v = int(os.path.getmtime(os.path.join(app.static_folder, filename)))
        except OSError:
            v = 0
        return f"/static/{filename}?v={v}"

    def digits(value):
        return "".join(ch for ch in (value or "") if ch.isdigit())

    @app.template_filter("first_phone")
    def first_phone(value):
        part = (value or "").replace("·", ",").split(",")[0]
        return "".join(ch for ch in part if ch.isdigit() or ch == "+")

    def wa_number(value):
        """Phone number for wa.me links: local Sri Lankan 0XXXXXXXXX becomes 94XXXXXXXXX."""
        d = digits(value)
        if len(d) == 10 and d.startswith("0"):
            d = "94" + d[1:]
        return d

    app.jinja_env.globals.update(asset=asset, img_url=img_url, digits=digits, wa_number=wa_number)

    @app.template_filter("money")
    def money(value):
        return f"{app.config['CURRENCY']} {float(value):,.2f}".replace(".00", "")

    @app.after_request
    def security_headers(resp):
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return resp

    with app.app_context():  # upgrade older databases automatically (safe to repeat)
        try:
            ensure_schema()
        except Exception:
            db.session.rollback()

    @app.cli.command("init-db")
    @click.option("--seed", is_flag=True, help="Add admin user and sample menu.")
    def init_db(seed):
        """Create tables (and optionally seed data)."""
        db.create_all()
        ensure_schema()
        click.echo("Tables created / updated.")
        if not seed:
            return
        username = os.getenv("ADMIN_USERNAME", "admin")
        if not User.query.filter_by(username=username).first():
            password = os.getenv("ADMIN_PASSWORD") or secrets.token_urlsafe(10)
            user = User(username=username)
            user.set_password(password)
            db.session.add(user)
            click.echo(f"Admin created -> username: {username}  password: {password}")
        if Category.query.count() == 0:
            n = load_menu(db, Category, MenuItem, ItemPrice)
            click.echo(f"Menu loaded: {n} items.")
        db.session.commit()

    @app.cli.command("import-menu")
    @click.option("--replace", is_flag=True, help="Delete the existing menu first.")
    def import_menu(replace):
        """Load the official EFC menu (adds missing items; --replace wipes first)."""
        db.create_all()
        ensure_schema()
        n = load_menu(db, Category, MenuItem, ItemPrice, replace=replace)
        click.echo(f"Imported {n} items.")

    @app.cli.command("create-admin")
    @click.argument("username")
    @click.password_option()
    def create_admin(username, password):
        """Create or reset an admin user."""
        user = User.query.filter_by(username=username).first() or User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        click.echo(f"Admin '{username}' saved.")

    return app
