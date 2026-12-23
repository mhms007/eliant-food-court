from datetime import date, datetime

from flask import (Blueprint, current_app, flash, redirect, render_template, request,
                   send_from_directory, session, url_for)

from .models import DAY_NAMES, Booking, Category, MenuItem, Message, Offer, db, local_today

bp = Blueprint("public", __name__)


def _clean(field: str, limit: int) -> str:
    return (request.form.get(field) or "").strip()[:limit]


def _booking_whatsapp_text(b: Booking) -> str:
    """The message the customer sends to the restaurant on WhatsApp."""
    title = "Event Catering Request" if b.kind == "catering" else "Table Booking Request"
    lines = [
        f"*{title}* (Ref #{b.id})",
        "",
        f"Name: {b.name}",
        f"Phone: {b.phone}",
    ]
    if b.email:
        lines.append(f"Email: {b.email}")
    lines.append(f"Date: {b.event_date.strftime('%a, %d %b %Y')}")
    if b.event_time:
        try:
            lines.append(f"Time: {datetime.strptime(b.event_time, '%H:%M').strftime('%I:%M %p').lstrip('0')}")
        except ValueError:
            lines.append(f"Time: {b.event_time}")
    lines.append(f"Guests: {b.guests}")
    if b.notes:
        lines += ["", "Event details:" if b.kind == "catering" else "Special requests:", b.notes]
    return "\n".join(lines)


@bp.route("/")
def index():
    featured = (
        MenuItem.query.filter_by(is_featured=True, is_available=True).limit(6).all()
    )
    categories = Category.query.order_by(Category.sort_order, Category.name).all()
    dishes = MenuItem.query.filter_by(is_available=True).count()
    return render_template("index.html", featured=featured, categories=categories, dishes=dishes)


@bp.route("/menu")
def menu():
    categories = Category.query.order_by(Category.sort_order, Category.name).all()
    return render_template("menu.html", categories=categories)


@bp.route("/offers")
def offers():
    today = local_today()
    active = Offer.query.filter_by(is_active=True).order_by(Offer.id.desc()).all()
    now = [o for o in active if o.runs_on(today)]
    later = [o for o in active if o not in now and not o.is_expired(today)]
    return render_template("offers.html", now=now, later=later, today=today, day_name=DAY_NAMES[today.weekday()])


@bp.route("/about")
def about():
    return render_template("about.html")


@bp.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        if _clean("website", 50):  # honeypot field, humans leave it empty
            return redirect(url_for("public.contact"))
        name, body = _clean("name", 100), _clean("body", 3000)
        email, phone = _clean("email", 150), _clean("phone", 30)
        if not name or not body or not (email or phone):
            flash("Please enter your name, a message, and an email or phone number.", "error")
            return render_template("contact.html", form=request.form), 400
        db.session.add(
            Message(name=name, email=email, phone=phone, subject=_clean("subject", 150), body=body)
        )
        db.session.commit()
        flash("Thank you! We received your message and will get back to you soon.", "success")
        return redirect(url_for("public.contact"))
    return render_template("contact.html", form={})


@bp.route("/reserve", methods=["GET", "POST"])
def reserve():
    kind = request.args.get("kind", "table")
    if request.method == "POST":
        if _clean("website", 50):
            return redirect(url_for("public.reserve"))
        kind = _clean("kind", 20)
        name, phone = _clean("name", 100), _clean("phone", 30)
        errors = []
        if kind not in ("table", "catering"):
            kind = "table"
        if not name or not phone:
            errors.append("Name and phone number are required.")
        try:
            event_date = datetime.strptime(request.form.get("event_date", ""), "%Y-%m-%d").date()
            if event_date < date.today():
                errors.append("Please choose today or a future date.")
        except ValueError:
            event_date = None
            errors.append("Please choose a valid date.")
        try:
            guests = int(request.form.get("guests", ""))
            if not 1 <= guests <= 1000:
                raise ValueError
        except ValueError:
            guests = None
            errors.append("Number of guests must be between 1 and 1000.")
        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("reserve.html", form=request.form, kind=kind, today=date.today()), 400
        booking = Booking(
            kind=kind, name=name, phone=phone, email=_clean("email", 150),
            event_date=event_date, event_time=_clean("event_time", 10),
            guests=guests, notes=_clean("notes", 2000),
        )
        db.session.add(booking)
        db.session.commit()
        # kept in the (signed) session so the details never appear in a URL
        session["wa_booking"] = {"id": booking.id, "text": _booking_whatsapp_text(booking)}
        flash("Request received! We will call you to confirm shortly.", "success")
        return redirect(url_for("public.reserve", kind=kind))
    sent = session.pop("wa_booking", None)
    return render_template("reserve.html", form={}, kind=kind, today=date.today(), sent=sent)


@bp.route("/favicon.ico")
def favicon():
    """Browsers ask for /favicon.ico at the site root (e.g. for bookmarks and PDFs)."""
    return send_from_directory(current_app.static_folder, "favicon.ico", mimetype="image/vnd.microsoft.icon",
                               max_age=60 * 60 * 24 * 7)
