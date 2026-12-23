import os
import uuid
from datetime import date, datetime, timedelta
from functools import wraps
from urllib.parse import urlparse

from flask import (Blueprint, abort, current_app, flash, redirect, render_template,
                   request, session, url_for)
from sqlalchemy import func
from werkzeug.utils import secure_filename

from .images import delete_image, process_upload
from .maps import map_urls
from .models import (DAY_NAMES, DEFAULT_SETTINGS, Booking, Category, ItemPrice,
                     MenuItem, Message, Offer, OfferItem, User, db, get_settings,
                     local_today, offers_running, save_setting)

bp = Blueprint("admin", __name__)


@bp.app_context_processor
def admin_counts():
    if not session.get("admin_id"):
        return {}
    return {
        "nav_unread": Message.query.filter_by(is_read=False).count(),
        "nav_pending": Booking.query.filter_by(status="pending").count(),
        "nav_last_booking": db.session.query(func.max(Booking.id)).scalar() or 0,
    }


# ---------- helpers ----------
def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin_id"):
            return redirect(url_for("admin.login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def _safe_next(target):
    if target and not urlparse(target).netloc and target.startswith("/admin"):
        return target
    return url_for("admin.dashboard")


def _upload(field, target, thumb, label):
    """Process an uploaded image field. Returns stored name, or None (flashes problems)."""
    fs = request.files.get(field)
    if not fs or not fs.filename:
        return None
    try:
        name, too_small = process_upload(fs, target=target, thumb=thumb)
    except ValueError as exc:
        flash(str(exc), "error")
        return None
    if too_small:
        flash(f"{label} is smaller than {target[0]}×{target[1]} px, so it may look soft. Larger is better.", "info")
    return name


def _num(raw):
    """Parse a non-negative money value, or None if blank/invalid."""
    try:
        value = round(float(str(raw).strip().replace(",", "")), 2)
    except (TypeError, ValueError):
        return None
    return value if value >= 0 else None


def _price_rows_from_form():
    """Read p_label[] / p_price[] rows. Returns (rows, ok)."""
    labels, values = request.form.getlist("p_label"), request.form.getlist("p_price")
    rows, ok = [], True
    for label, raw in zip(labels, values):
        if not label.strip() and not raw.strip():
            continue
        price = _num(raw)
        if price is None:
            ok = False
        rows.append((label.strip()[:60], price))
    return rows, ok and bool(rows)


def _detach_offer_items(item_ids):
    """Keep offer lines (their name is stored) when a menu item is deleted."""
    if item_ids:
        OfferItem.query.filter(OfferItem.menu_item_id.in_(item_ids)).update(
            {"menu_item_id": None}, synchronize_session=False
        )


# ---------- auth ----------
@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(username=(request.form.get("username") or "").strip()).first()
        if user and user.check_password(request.form.get("password", "")):
            session.clear()
            session["admin_id"] = user.id
            session["admin_name"] = user.username
            return redirect(_safe_next(request.args.get("next")))
        flash("Incorrect username or password.", "error")
        return render_template("admin/login.html"), 401
    return render_template("admin/login.html")


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("admin.login"))


# ---------- dashboard ----------
@bp.route("/")
@login_required
def dashboard():
    today = date.today()
    stats = {
        "menu_items": MenuItem.query.count(),
        "categories": Category.query.count(),
        "unread": Message.query.filter_by(is_read=False).count(),
        "pending": Booking.query.filter_by(status="pending").count(),
        "upcoming": Booking.query.filter(
            Booking.event_date >= today, Booking.status.in_(["pending", "confirmed"])
        ).count(),
        "hidden": MenuItem.query.filter_by(is_available=False).count(),
        "offers_today": len(offers_running()),
    }
    # bookings received in the last 7 days, for the mini bar chart
    start = today - timedelta(days=6)
    rows = (
        db.session.query(func.date(Booking.created_at), func.count(Booking.id))
        .filter(Booking.created_at >= datetime.combine(start, datetime.min.time()))
        .group_by(func.date(Booking.created_at))
        .all()
    )
    counts = {str(d): n for d, n in rows}
    chart = []
    for i in range(7):
        d = start + timedelta(days=i)
        chart.append({"label": d.strftime("%a"), "n": counts.get(d.isoformat(), 0)})
    peak = max([c["n"] for c in chart] + [1])
    recent_messages = Message.query.order_by(Message.created_at.desc()).limit(5).all()
    upcoming = (
        Booking.query.filter(Booking.event_date >= today, Booking.status != "cancelled")
        .order_by(Booking.event_date, Booking.event_time)
        .limit(6)
        .all()
    )
    pending_list = (
        Booking.query.filter_by(status="pending")
        .order_by(Booking.event_date, Booking.event_time)
        .limit(5)
        .all()
    )
    return render_template(
        "admin/dashboard.html", live_offers=offers_running(), stats=stats, chart=chart, peak=peak,
        recent_messages=recent_messages, upcoming=upcoming, pending_list=pending_list,
        now=datetime.now(), today=today,
        newest=Booking.query.order_by(Booking.created_at.desc(), Booking.id.desc()).limit(5).all(),
    )


# ---------- categories ----------
@bp.route("/categories", methods=["GET", "POST"])
@login_required
def categories():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()[:80]
        if not name:
            flash("Category name is required.", "error")
        elif Category.query.filter(func.lower(Category.name) == name.lower()).first():
            flash("That category already exists.", "error")
        else:
            db.session.add(
                Category(
                    name=name,
                    icon=(request.form.get("icon") or "🍽️").strip()[:8],
                    sort_order=(db.session.query(func.max(Category.sort_order)).scalar() or 0) + 1,
                )
            )
            db.session.commit()
            flash("Category added.", "success")
        return redirect(url_for("admin.categories"))
    cats = Category.query.order_by(Category.sort_order, Category.name).all()
    return render_template("admin/categories.html", categories=cats)


@bp.route("/categories/<int:cid>/edit", methods=["POST"])
@login_required
def category_edit(cid):
    cat = db.get_or_404(Category, cid)
    name = (request.form.get("name") or "").strip()[:80]
    if name:
        cat.name = name
        cat.icon = (request.form.get("icon") or cat.icon).strip()[:8]
        db.session.commit()
        flash("Category updated.", "success")
    else:
        flash("Name cannot be empty.", "error")
    return redirect(url_for("admin.categories"))


@bp.route("/categories/<int:cid>/move/<direction>", methods=["POST"])
@login_required
def category_move(cid, direction):
    """Move a category one place up or down, then renumber 0..n so the order is always clean."""
    cats = Category.query.order_by(Category.sort_order, Category.name, Category.id).all()
    idx = next((i for i, c in enumerate(cats) if c.id == cid), None)
    if idx is None:
        abort(404)
    j = idx - 1 if direction == "up" else idx + 1 if direction == "down" else idx
    if 0 <= j < len(cats) and j != idx:
        cats[idx], cats[j] = cats[j], cats[idx]
    for n, c in enumerate(cats):
        c.sort_order = n
    db.session.commit()
    return redirect(url_for("admin.categories", _anchor=f"cat{cid}"))


@bp.route("/categories/<int:cid>/delete", methods=["POST"])
@login_required
def category_delete(cid):
    cat = db.get_or_404(Category, cid)
    _detach_offer_items([i.id for i in cat.items])
    for item in cat.items:
        delete_image(item.image)
    db.session.delete(cat)
    db.session.commit()
    flash("Category and its items deleted.", "success")
    return redirect(url_for("admin.categories"))


# ---------- menu items ----------
@bp.route("/items")
@login_required
def items():
    q = (request.args.get("q") or "").strip()
    cat_id = request.args.get("category", type=int)
    query = MenuItem.query
    if q:
        query = query.filter(MenuItem.name.ilike(f"%{q}%"))
    if cat_id:
        query = query.filter_by(category_id=cat_id)
    rows = query.order_by(MenuItem.category_id, MenuItem.name).all()
    cats = Category.query.order_by(Category.sort_order, Category.name).all()
    return render_template("admin/items.html", items=rows, categories=cats, q=q, cat_id=cat_id)


def _fill_item(item):
    name = (request.form.get("name") or "").strip()[:120]
    prices, prices_ok = _price_rows_from_form()
    category_id = request.form.get("category_id", type=int)
    if not name or not prices_ok or not db.session.get(Category, category_id or 0):
        flash("Name, a category and at least one valid price are required.", "error")
        return False
    item.name = name
    item.price = min(p for _, p in prices)
    item.prices = [ItemPrice(label=l, price=p, sort_order=i) for i, (l, p) in enumerate(prices)]
    item.category_id = category_id
    item.description = (request.form.get("description") or "").strip()[:300]
    item.is_available = bool(request.form.get("is_available"))
    item.is_featured = bool(request.form.get("is_featured"))
    new_image = _upload("image", (800, 800), (240, 240), "Dish photo")
    if new_image:
        delete_image(item.image)
        item.image = new_image
    elif request.form.get("remove_image"):
        delete_image(item.image)
        item.image = None
    return True


def _form_price_rows(item):
    """Rows to prefill the price editor with."""
    if request.method == "POST":
        return list(zip(request.form.getlist("p_label"), request.form.getlist("p_price")))
    if item:
        return [(l, f"{float(p):g}") for l, p in item.price_rows]
    return [("Regular", "")]


@bp.route("/items/new", methods=["GET", "POST"])
@login_required
def item_new():
    cats = Category.query.order_by(Category.sort_order, Category.name).all()
    if not cats:
        flash("Create a category first.", "error")
        return redirect(url_for("admin.categories"))
    if request.method == "POST":
        item = MenuItem()
        if _fill_item(item):
            db.session.add(item)
            db.session.commit()
            flash("Menu item added.", "success")
            return redirect(url_for("admin.items"))
        return render_template("admin/item_form.html", item=None, categories=cats, form=request.form, price_rows=_form_price_rows(None)), 400
    return render_template("admin/item_form.html", item=None, categories=cats, form={}, price_rows=_form_price_rows(None))


@bp.route("/items/<int:iid>/edit", methods=["GET", "POST"])
@login_required
def item_edit(iid):
    item = db.get_or_404(MenuItem, iid)
    cats = Category.query.order_by(Category.sort_order, Category.name).all()
    if request.method == "POST":
        if _fill_item(item):
            db.session.commit()
            flash("Menu item updated.", "success")
            return redirect(url_for("admin.items"))
        db.session.rollback()
        return render_template("admin/item_form.html", item=item, categories=cats, form=request.form, price_rows=_form_price_rows(item)), 400
    return render_template("admin/item_form.html", item=item, categories=cats, form={}, price_rows=_form_price_rows(item))


@bp.route("/items/<int:iid>/toggle", methods=["POST"])
@login_required
def item_toggle(iid):
    item = db.get_or_404(MenuItem, iid)
    item.is_available = not item.is_available
    db.session.commit()
    return redirect(request.referrer or url_for("admin.items"))


@bp.route("/items/<int:iid>/delete", methods=["POST"])
@login_required
def item_delete(iid):
    item = db.get_or_404(MenuItem, iid)
    delete_image(item.image)
    _detach_offer_items([item.id])
    db.session.delete(item)
    db.session.commit()
    flash("Menu item deleted.", "success")
    return redirect(url_for("admin.items"))


# ---------- quick price list ----------
@bp.route("/prices", methods=["GET", "POST"])
@login_required
def prices():
    cats = Category.query.order_by(Category.sort_order, Category.name).all()
    if request.method == "POST":
        updates, ok = [], True
        for cat in cats:
            for item in cat.items:
                if f"i{item.id}" not in request.form:
                    continue
                item.is_available = f"a{item.id}" in request.form
                for pr in item.prices:
                    value = _num(request.form.get(f"p{pr.id}"))
                    if value is None:
                        ok = False
                        flash(f"Invalid price for {item.name} ({pr.label or 'price'}).", "error")
                    else:
                        updates.append((item, pr, value, request.form.get(f"l{pr.id}", pr.label).strip()[:60]))
        if ok:
            for item, pr, value, label in updates:
                pr.price, pr.label = value, label
                item.price = min(p.price for p in item.prices)
            db.session.commit()
            flash("Prices updated.", "success")
        else:
            db.session.rollback()
        return redirect(url_for("admin.prices"))
    return render_template("admin/prices.html", categories=cats)


# ---------- special offers ----------
def _offer_rows_from_form():
    f = request.form
    return list(zip(f.getlist("oi_item"), f.getlist("oi_name"), f.getlist("oi_label"),
                    f.getlist("oi_price"), f.getlist("oi_regular")))


def _fill_offer(offer):
    title = (request.form.get("title") or "").strip()[:120]
    if not title:
        flash("Offer title is required.", "error")
        return False
    days = sorted({int(d) for d in request.form.getlist("days") if d.isdigit() and 0 <= int(d) <= 6})
    dates = []
    for key in ("start_date", "end_date"):
        raw = (request.form.get(key) or "").strip()
        try:
            dates.append(datetime.strptime(raw, "%Y-%m-%d").date() if raw else None)
        except ValueError:
            flash("Please enter valid dates.", "error")
            return False
    if dates[0] and dates[1] and dates[1] < dates[0]:
        flash("End date cannot be before the start date.", "error")
        return False
    lines = []
    for item_id, name, label, price, regular in _offer_rows_from_form():
        if not (item_id or name.strip() or price.strip()):
            continue
        menu_item = db.session.get(MenuItem, int(item_id)) if item_id.isdigit() else None
        name = name.strip()[:120] or (menu_item.name if menu_item else "")
        offer_price = _num(price)
        if not name or offer_price is None:
            flash("Every offer item needs an item (or name) and a valid offer price.", "error")
            return False
        regular_price = _num(regular)
        if regular_price is None and menu_item:
            match = [p for l, p in menu_item.price_rows if l.lower() == label.strip().lower()]
            regular_price = float(match[0] if match else min(p for _, p in menu_item.price_rows))
        lines.append(OfferItem(menu_item_id=menu_item.id if menu_item else None, name=name,
                               label=label.strip()[:60], offer_price=offer_price,
                               regular_price=regular_price))
    if not lines:
        flash("Add at least one item to the offer.", "error")
        return False
    offer.title = title
    offer.description = (request.form.get("description") or "").strip()[:300]
    offer.days = ",".join(map(str, days))
    offer.start_date, offer.end_date = dates
    offer.is_active = bool(request.form.get("is_active"))
    offer.items = lines
    new_image = _upload("image", (1080, 1080), (540, 540), "Offer image")
    if new_image:
        delete_image(offer.image)
        offer.image = new_image
    elif request.form.get("remove_image"):
        delete_image(offer.image)
        offer.image = None
    return True


def _offer_form(offer, status=200):
    if request.method == "POST":
        rows = [dict(item=a, name=b, label=c, price=d, regular=e) for a, b, c, d, e in _offer_rows_from_form()]
        selected = {int(d) for d in request.form.getlist("days") if d.isdigit()}
    elif offer:
        rows = [dict(item=i.menu_item_id or "", name=i.name, label=i.label,
                     price=f"{float(i.offer_price):g}",
                     regular=f"{float(i.regular_price):g}" if i.regular_price is not None else "")
                for i in offer.items]
        selected = set(offer.day_list)
    else:
        rows, selected = [dict(item="", name="", label="", price="", regular="")], set()
    menu = Category.query.order_by(Category.sort_order, Category.name).all()
    return render_template("admin/offer_form.html", offer=offer, rows=rows, selected=selected,
                           day_names=DAY_NAMES, menu=menu, form=request.form if request.method == "POST" else {}), status


@bp.route("/offers")
@login_required
def offers():
    today = local_today()
    rows = Offer.query.order_by(Offer.is_active.desc(), Offer.id.desc()).all()
    return render_template("admin/offers.html", offers=rows, today=today)


@bp.route("/offers/new", methods=["GET", "POST"])
@login_required
def offer_new():
    if request.method == "POST":
        offer = Offer()
        if _fill_offer(offer):
            db.session.add(offer)
            db.session.commit()
            flash("Special offer created.", "success")
            return redirect(url_for("admin.offers"))
        return _offer_form(None, 400)
    return _offer_form(None)


@bp.route("/offers/<int:oid>/edit", methods=["GET", "POST"])
@login_required
def offer_edit(oid):
    offer = db.get_or_404(Offer, oid)
    if request.method == "POST":
        if _fill_offer(offer):
            db.session.commit()
            flash("Special offer updated.", "success")
            return redirect(url_for("admin.offers"))
        db.session.rollback()
        return _offer_form(offer, 400)
    return _offer_form(offer)


@bp.route("/offers/<int:oid>/toggle", methods=["POST"])
@login_required
def offer_toggle(oid):
    offer = db.get_or_404(Offer, oid)
    offer.is_active = not offer.is_active
    db.session.commit()
    return redirect(url_for("admin.offers"))


@bp.route("/offers/<int:oid>/delete", methods=["POST"])
@login_required
def offer_delete(oid):
    offer = db.get_or_404(Offer, oid)
    delete_image(offer.image)
    db.session.delete(offer)
    db.session.commit()
    flash("Special offer deleted.", "success")
    return redirect(url_for("admin.offers"))


# ---------- messages ----------
@bp.route("/messages")
@login_required
def messages():
    rows = Message.query.order_by(Message.created_at.desc()).all()
    return render_template("admin/messages.html", messages=rows)


@bp.route("/messages/<int:mid>/toggle", methods=["POST"])
@login_required
def message_toggle(mid):
    msg = db.get_or_404(Message, mid)
    msg.is_read = not msg.is_read
    db.session.commit()
    return redirect(url_for("admin.messages"))


@bp.route("/messages/<int:mid>/delete", methods=["POST"])
@login_required
def message_delete(mid):
    db.session.delete(db.get_or_404(Message, mid))
    db.session.commit()
    flash("Message deleted.", "success")
    return redirect(url_for("admin.messages"))


# ---------- bookings ----------
@bp.route("/bookings")
@login_required
def bookings():
    status = request.args.get("status")
    query = Booking.query
    if status in Booking.STATUSES:
        query = query.filter_by(status=status)
    rows = query.order_by(Booking.event_date.desc(), Booking.created_at.desc()).all()
    counts = dict(db.session.query(Booking.status, func.count(Booking.id)).group_by(Booking.status).all())
    return render_template("admin/bookings.html", bookings=rows, status=status, statuses=Booking.STATUSES,
                           counts=counts, total=sum(counts.values()), today=date.today())


@bp.route("/bookings/poll")
@login_required
def bookings_poll():
    """Polled by admin pages so new bookings show up without a manual refresh."""
    since = request.args.get("since", 0, type=int)
    fresh = Booking.query.filter(Booking.id > since).order_by(Booking.id).limit(10).all()
    return {
        "last": db.session.query(func.max(Booking.id)).scalar() or 0,
        "pending": Booking.query.filter_by(status="pending").count(),
        "new": [
            {"id": b.id, "name": b.name, "kind": b.kind, "guests": b.guests,
             "date": b.event_date.strftime("%d %b")}
            for b in fresh
        ],
    }


@bp.route("/bookings/<int:bid>/status", methods=["POST"])
@login_required
def booking_status(bid):
    booking = db.get_or_404(Booking, bid)
    new = request.form.get("status")
    if new in Booking.STATUSES:
        booking.status = new
        db.session.commit()
        flash("Booking status updated.", "success")
    return redirect(request.referrer or url_for("admin.bookings"))


@bp.route("/bookings/<int:bid>/delete", methods=["POST"])
@login_required
def booking_delete(bid):
    db.session.delete(db.get_or_404(Booking, bid))
    db.session.commit()
    flash("Booking deleted.", "success")
    return redirect(url_for("admin.bookings"))


# ---------- settings & account ----------
@bp.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    if request.method == "POST":
        current = get_settings()
        for key in DEFAULT_SETTINGS:
            if key not in ("hero_image", "map_embed", "map_link"):
                save_setting(key, (request.form.get(key) or "").strip()[:2000])
        raw_map = (request.form.get("map_link") or "").strip()[:2000]
        if raw_map != current.get("map_link") or not current.get("map_embed"):
            embed, link, ok = map_urls(raw_map)
            save_setting("map_link", link or raw_map)
            save_setting("map_embed", embed[:2000])
            if not ok:
                flash("Couldn't read a location from that Google Maps link, so the map is hidden. "
                      "Try Share → Copy link in Google Maps.", "error")
        hero = _upload("hero_image", (1920, 1080), None, "Hero image")
        if hero:
            delete_image(current.get("hero_image"))
            save_setting("hero_image", hero)
        elif request.form.get("remove_hero"):
            delete_image(current.get("hero_image"))
            save_setting("hero_image", "")
        db.session.commit()
        flash("Website details saved.", "success")
        return redirect(url_for("admin.settings"))
    return render_template("admin/settings.html", values=get_settings())


@bp.route("/password", methods=["GET", "POST"])
@login_required
def password():
    if request.method == "POST":
        user = db.session.get(User, session["admin_id"])
        new = request.form.get("new_password", "")
        if not user.check_password(request.form.get("current_password", "")):
            flash("Current password is incorrect.", "error")
        elif len(new) < 8:
            flash("New password must be at least 8 characters.", "error")
        elif new != request.form.get("confirm_password"):
            flash("New passwords do not match.", "error")
        else:
            user.set_password(new)
            db.session.commit()
            flash("Password changed.", "success")
            return redirect(url_for("admin.dashboard"))
    return render_template("admin/password.html")
