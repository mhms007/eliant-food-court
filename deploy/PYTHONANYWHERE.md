# Put Eliant Food Court live on PythonAnywhere

You need the two files from the `eliant-deploy` folder on your Desktop:
`eliant-food-court.zip` (the website) and `eliant-database.sql` (your menu, prices, offers, settings, admin login).

In every command below, replace **YOURUSERNAME** with your PythonAnywhere username.

---

## 1. Create the account
Sign up at https://www.pythonanywhere.com (the free "Beginner" plan is fine to start).
Your site will be at `https://YOURUSERNAME.pythonanywhere.com`.

## 2. Upload the files
**Files** tab → upload `eliant-food-court.zip` and `eliant-database.sql` into `/home/YOURUSERNAME/`.

## 3. Unzip and install
**Consoles** tab → **Bash**, then run:
```bash
unzip eliant-food-court.zip
cd eliant-food-court
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 4. Create the MySQL database
**Databases** tab:
1. Set a MySQL password and write it down.
2. Under "Create a database" type `eliant` and press Create. Its full name is `YOURUSERNAME$eliant`.
3. Note the "Database host address": `YOURUSERNAME.mysql.pythonanywhere-services.com`

Back in the Bash console, load your data (it asks for the MySQL password):
```bash
mysql -u YOURUSERNAME -h YOURUSERNAME.mysql.pythonanywhere-services.com -p 'YOURUSERNAME$eliant' < ~/eliant-database.sql
```

## 5. Create the settings file
```bash
cd ~/eliant-food-court
python -c "import secrets; print(secrets.token_hex(32))"   # copy the output
nano .env
```
Paste this, filling in your values, then press Ctrl+O, Enter, Ctrl+X:
```
SECRET_KEY=paste-the-long-random-text-here
MYSQL_HOST=YOURUSERNAME.mysql.pythonanywhere-services.com
MYSQL_PORT=3306
MYSQL_USER=YOURUSERNAME
MYSQL_PASSWORD=your-mysql-password-from-step-4
MYSQL_DATABASE=YOURUSERNAME$eliant
SECURE_COOKIES=1
```

## 6. Create the web app
**Web** tab → **Add a new web app** → Next → **Manual configuration** → **Python 3.11** → Next.

Then on the Web tab:
- **Virtualenv:** `/home/YOURUSERNAME/eliant-food-court/venv`
- **Static files:** URL `/static/`, Directory `/home/YOURUSERNAME/eliant-food-court/app/static`
- **Security:** turn **Force HTTPS** on
- **WSGI configuration file:** click the link, delete everything in it, paste the contents of
  `deploy/pythonanywhere_wsgi.py` (with YOURUSERNAME replaced), and Save.

Press the green **Reload** button. Open `https://YOURUSERNAME.pythonanywhere.com`. The site is live.

## 7. After it works
- Log in at `/admin` with the **same username and password you use on your computer**, then change the password (Admin → Password).
- Check **Admin → Website details** (WhatsApp number, phone, address).
- Delete `eliant-database.sql` from the Files tab. It contains customer bookings.
- Make a test booking from your phone and check that WhatsApp opens.

## Good to know
- **Free plan:** log in and press "Run until 3 months from today" on the Web tab every 3 months, or the site stops.
- **Your own domain** (e.g. eliantfoodcourt.lk) needs a paid plan (about $5/month). Then add the domain on the Web tab and point its DNS CNAME to `webapp-XXXX.pythonanywhere.com` as shown there.
- **Updating the site later:** upload the changed files, then press **Reload** on the Web tab.
- If something breaks, the **Error log** link on the Web tab shows why.
