from datetime import date, datetime
from zoneinfo import ZoneInfo

from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, raw: str) -> None:
        self.password_hash = generate_password_hash(raw)

    def check_password(self, raw: str) -> bool:
        return check_password_hash(self.password_hash, raw)


class Category(db.Model):
    __tablename__ = "categories"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    icon = db.Column(db.String(16), default="🍽️")
    sort_order = db.Column(db.Integer, default=0)

    @property
    def cover(self):
        """A real photo for this category: first available dish that has one."""
        for i in self.items:
            if i.image and i.is_available:
                return i.image
        return None

    items = db.relationship(
        "MenuItem",
        backref="category",
        cascade="all, delete-orphan",
        order_by="MenuItem.id",
    )


class MenuItem(db.Model):
    __tablename__ = "menu_items"
    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(
        db.Integer, db.ForeignKey("categories.id", ondelete="CASCADE"), nullable=False
    )
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(300), default="")
    price = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    image = db.Column(db.String(255))
    is_available = db.Column(db.Boolean, default=True, nullable=False)
    is_featured = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    prices = db.relationship(
        "ItemPrice",
        backref="item",
        cascade="all, delete-orphan",
        order_by="ItemPrice.sort_order, ItemPrice.id",
    )

    @property
    def price_rows(self):
        """Price options to display: [(label, price)], falling back to the base price."""
        if self.prices:
            return [(p.label, p.price) for p in self.prices]
        return [("", self.price)]

    @property
    def prices_text(self):
        return "\n".join(f"{l} = {float(p):g}" if l else f"{float(p):g}" for l, p in self.price_rows)


class ItemPrice(db.Model):
    """One price option of a menu item (Regular / Meals / 4 pcs / Full ...)."""

    __tablename__ = "item_prices"
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(
        db.Integer, db.ForeignKey("menu_items.id", ondelete="CASCADE"), nullable=False
    )
    label = db.Column(db.String(60), nullable=False, default="")
    price = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    sort_order = db.Column(db.Integer, default=0)


class Message(db.Model):
    __tablename__ = "messages"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150))
    phone = db.Column(db.String(30))
    subject = db.Column(db.String(150))
    body = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Booking(db.Model):
    """Table reservations and event catering requests."""

    __tablename__ = "bookings"
    STATUSES = ("pending", "confirmed", "completed", "cancelled")
    id = db.Column(db.Integer, primary_key=True)
    kind = db.Column(db.String(20), nullable=False, default="table")  # table | catering
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    email = db.Column(db.String(150))
    event_date = db.Column(db.Date, nullable=False)
    event_time = db.Column(db.String(10))
    guests = db.Column(db.Integer, nullable=False, default=2)
    notes = db.Column(db.Text)
    status = db.Column(db.String(20), nullable=False, default="pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def local_today() -> date:
    """Today's date in Sri Lanka time (falls back to server date)."""
    try:
        return datetime.now(ZoneInfo("Asia/Colombo")).date()
    except Exception:
        return date.today()


class Offer(db.Model):
    """A special offer that runs on chosen weekdays and/or a date range."""

    __tablename__ = "offers"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(300), default="")
    days = db.Column(db.String(20), default="")  # "0,4" = Mon, Fri ; empty = every day
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    image = db.Column(db.String(255))  # 1080x1080 WebP
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    items = db.relationship(
        "OfferItem", backref="offer", cascade="all, delete-orphan", order_by="OfferItem.id"
    )

    @property
    def cover(self):
        """Fallback picture for an offer without its own poster: a linked dish photo."""
        for i in self.items:
            if i.menu_item and i.menu_item.image:
                return i.menu_item.image
        return None

    @property
    def day_list(self):
        return [int(d) for d in (self.days or "").split(",") if d.strip().isdigit()]

    def runs_on(self, day: date) -> bool:
        if not self.is_active:
            return False
        if self.start_date and day < self.start_date:
            return False
        if self.end_date and day > self.end_date:
            return False
        return not self.day_list or day.weekday() in self.day_list

    def is_expired(self, day: date) -> bool:
        return bool(self.end_date and day > self.end_date)

    @property
    def schedule_text(self):
        days = self.day_list
        if not days or len(days) == 7:
            text = "Every day"
        elif len(days) == 1:
            text = f"Every {DAY_NAMES[days[0]]}"
        else:
            text = "Every " + ", ".join(DAY_NAMES[d][:3] for d in days)
        if self.start_date and self.end_date and self.start_date == self.end_date:
            return f"{self.start_date:%a, %d %b %Y}"
        if self.start_date and self.end_date:
            text += f" · {self.start_date:%d %b} – {self.end_date:%d %b %Y}"
        elif self.start_date:
            text += f" · from {self.start_date:%d %b %Y}"
        elif self.end_date:
            text += f" · until {self.end_date:%d %b %Y}"
        return text


class OfferItem(db.Model):
    __tablename__ = "offer_items"
    id = db.Column(db.Integer, primary_key=True)
    offer_id = db.Column(
        db.Integer, db.ForeignKey("offers.id", ondelete="CASCADE"), nullable=False
    )
    menu_item_id = db.Column(
        db.Integer, db.ForeignKey("menu_items.id", ondelete="SET NULL"), nullable=True
    )
    name = db.Column(db.String(120), nullable=False)  # copied from menu item or typed
    label = db.Column(db.String(60), default="")  # e.g. "Meals"
    offer_price = db.Column(db.Numeric(10, 2), nullable=False)
    regular_price = db.Column(db.Numeric(10, 2))  # shown struck-through
    menu_item = db.relationship("MenuItem")


def ensure_schema():
    """Tiny auto-migration: add columns introduced after the first release."""
    from sqlalchemy import inspect, text

    insp = inspect(db.engine)
    if insp.has_table("offers") and "image" not in [c["name"] for c in insp.get_columns("offers")]:
        db.session.execute(text("ALTER TABLE offers ADD COLUMN image VARCHAR(255) NULL"))
        db.session.commit()


def offers_running(day: date = None):
    day = day or local_today()
    return [o for o in Offer.query.filter_by(is_active=True).order_by(Offer.id.desc()).all() if o.runs_on(day)]


class Setting(db.Model):
    __tablename__ = "settings"
    key = db.Column(db.String(50), primary_key=True)
    value = db.Column(db.Text, default="")


DEFAULT_SETTINGS = {
    "tagline": "Many cuisines. One happy table.",
    "about": (
        "Eliant Food Court is a multi-cuisine, family-friendly dining spot in Ninthavur. "
        "From Sri Lankan rice & curry and kottu to fast-food favourites, fresh juices and "
        "desserts, we serve affordable, hygienic meals made fresh every day."
    ),
    "address": "MHM Ashraf Square, Ninthavur - 24",
    "phone": "067 205 5520 · 076 885 1516 · 075 654 0456",
    "whatsapp": "",
    "email": "efcninthavur@gmail.com",
    "hours": "Daily 10:00 AM – 10:00 PM",
    "facebook": "https://web.facebook.com/p/Efc-ELIANT-FOOD-COURT-100057376994470/",
    "map_link": "",
    "map_embed": "",
    "hero_image": "",
}


def get_settings() -> dict:
    data = dict(DEFAULT_SETTINGS)
    for s in Setting.query.all():
        data[s.key] = s.value or ""
    return data


def save_setting(key: str, value: str) -> None:
    row = db.session.get(Setting, key)
    if row is None:
        db.session.add(Setting(key=key, value=value))
    else:
        row.value = value
