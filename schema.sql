-- Eliant Food Court: MySQL schema (optional; `flask --app run init-db` creates/updates this automatically)
CREATE DATABASE IF NOT EXISTS eliant_food_court CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE eliant_food_court;

CREATE TABLE users (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	username VARCHAR(50) NOT NULL, 
	password_hash VARCHAR(255) NOT NULL, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE categories (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	name VARCHAR(80) NOT NULL, 
	icon VARCHAR(16), 
	sort_order INTEGER, 
	PRIMARY KEY (id), 
	UNIQUE (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE menu_items (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	category_id INTEGER NOT NULL, 
	name VARCHAR(120) NOT NULL, 
	description VARCHAR(300), 
	price NUMERIC(10, 2) NOT NULL, 
	image VARCHAR(255), 
	is_available BOOL NOT NULL, 
	is_featured BOOL NOT NULL, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(category_id) REFERENCES categories (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE item_prices (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	item_id INTEGER NOT NULL, 
	label VARCHAR(60) NOT NULL, 
	price NUMERIC(10, 2) NOT NULL, 
	sort_order INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(item_id) REFERENCES menu_items (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE offers (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	title VARCHAR(120) NOT NULL, 
	description VARCHAR(300), 
	days VARCHAR(20), 
	start_date DATE, 
	end_date DATE, 
	image VARCHAR(255), 
	is_active BOOL NOT NULL, 
	created_at DATETIME, 
	PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE offer_items (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	offer_id INTEGER NOT NULL, 
	menu_item_id INTEGER, 
	name VARCHAR(120) NOT NULL, 
	label VARCHAR(60), 
	offer_price NUMERIC(10, 2) NOT NULL, 
	regular_price NUMERIC(10, 2), 
	PRIMARY KEY (id), 
	FOREIGN KEY(offer_id) REFERENCES offers (id) ON DELETE CASCADE, 
	FOREIGN KEY(menu_item_id) REFERENCES menu_items (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE messages (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	name VARCHAR(100) NOT NULL, 
	email VARCHAR(150), 
	phone VARCHAR(30), 
	subject VARCHAR(150), 
	body TEXT NOT NULL, 
	is_read BOOL NOT NULL, 
	created_at DATETIME, 
	PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE bookings (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	kind VARCHAR(20) NOT NULL, 
	name VARCHAR(100) NOT NULL, 
	phone VARCHAR(30) NOT NULL, 
	email VARCHAR(150), 
	event_date DATE NOT NULL, 
	event_time VARCHAR(10), 
	guests INTEGER NOT NULL, 
	notes TEXT, 
	status VARCHAR(20) NOT NULL, 
	created_at DATETIME, 
	PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE settings (
	`key` VARCHAR(50) NOT NULL, 
	value TEXT, 
	PRIMARY KEY (`key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
