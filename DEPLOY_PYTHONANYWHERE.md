# BarberBook ni PythonAnywhere ga deploy qilish

Quyidagi ko‘rsatmalarda `<YOUR_USERNAME>`, `<DOMAIN>`, `<REPOSITORY_URL>` va
`<PROJECT_FOLDER>` ni o‘zingizning haqiqiy qiymatlaringiz bilan almashtiring.
Buyruqlar PythonAnywhere Bash konsolida bajariladi.

## 1. Hisobga kirish

1. [PythonAnywhere](https://www.pythonanywhere.com/) sahifasiga kiring.
2. Bepul akkount DNS nomi odatda
   `https://<YOUR_USERNAME>.pythonanywhere.com` ko‘rinishda bo‘ladi.
3. **Account** bo‘limidan hisob foydalanuvchi nomini va mavjud Python versiyalarini tekshiring.

## 2. Loyihani yuklash

GitHub variantini tavsiya qilamiz:

```bash
cd ~
git clone <REPOSITORY_URL> BarberBook
cd ~/BarberBook
git status
```

Lokaldagi mavjud `db.sqlite3` `.gitignore` tufayli GitHubga yuklanmaydi.
Yangi bo‘sh hostingda yangi ma’lumotlar bazasi yaratish uchun migrations yetarli.
Lokal ma’lumotlarni saqlab ko‘chirish zarur bo‘lsa, avval uni lokaldan ehtiyot nusxalab
olang; so‘ng PythonAnywhere **Files** sahifasi orqali serverdagi loyiha papkasiga
yuklang. Mavjud server bazasini Git pull yoki migration bilan almashtirmang.

GitHubdan boshqa usul:

- PythonAnywhere **Files** sahifasiga ZIP yuklang.
- Uni Bash konsolda oching:

```bash
cd ~
unzip <ARCHIVE_NAME>.zip -d BarberBook
cd ~/BarberBook
```

## 3. Virtual environment

Avval bashda tanlangan Pythonni tekshiring:

```bash
python3 --version
```

Keyin virtual environment yarating:

```bash
cd ~
mkvirtualenv --python=$(which python3) barberbook-venv
workon barberbook-venv
```

Console ochilganda qayta faollashtirish uchun:

```bash
workon barberbook-venv
```

## 4. Kutubxonalarni o‘rnatish

```bash
cd ~/BarberBook
pip install --upgrade pip
pip install -r requirements.txt
python -m django --version
python -c "import PIL, django; print('Django:', django.get_version(), 'Pillow:', PIL.__version__)"
```

Loyihada faqat Django 5.2 va Pillow ishlatiladi. Python versiya mosligi bilan
`Django>=5.2,<6.0` talablari va tanlangan Python interpreterdan foydalaniladi.

## 5. Django migratsiyalari

Avval yangi schema o‘zgarmaganligini tekshiring:

```bash
cd ~/BarberBook
workon barberbook-venv
python manage.py makemigrations --check --dry-run
```

Migrationlar bo‘lmasa hali o‘zgarmaydi. So‘ng faqat kerakli migratsiyalarni bajaring:

```bash
python manage.py migrate --noinput
python manage.py showmigrations
python manage.py check --deploy
```

`check --deploy` xabarlari production SECRET_KEY, hosts va HTTPS haqida bo‘lishi mumkin;
ularni quyidagi WSGI environmentlar sozlangach tekshiring.
`flush`, `migrate zero` yoki `reset` buyruqlarini foydalanmang.

## 6. Superuser

```bash
cd ~/BarberBook
workon barberbook-venv
python manage.py createsuperuser
```

## 7. Static va media papkalar

```bash
cd ~/BarberBook
mkdir -p staticfiles media
python manage.py collectstatic --noinput
```

Bu buyruq CSS/JS va Django admin static fayllarini `staticfiles/` ga yig‘adi.
Loyiha `profile_image` uchun `barbers/` va `customers/` ichiga media saqlaydi.

## 8. Web app yaratish

PythonAnywhere bosh sahifasida:

1. **Web** bo‘limiga o‘ting.
2. **Add a new web app** tugmasini bosing.
3. Bepul akkaunt uchun domainni tasdiqlang.
4. **Manual configuration** ni tanlang.
5. `python3 --version` natijasiga mos Python versiyasini tanlang.
6. **Virtualenv** maydoniga quyidagini kiriting:
   `/home/<YOUR_USERNAME>/.virtualenvs/barberbook-venv`

## 9. WSGI sozlash

**Web > WSGI configuration file** havolasini oching. Fayldagi mavjud Django misolini
o‘chirmasdan, quyidagi konfiguratsiyani unga mos yozing:

```python
import os
import sys

project_home = '/home/<YOUR_USERNAME>/BarberBook'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

os.environ['DJANGO_DEBUG'] = 'False'
os.environ['DJANGO_SECRET_KEY'] = '<LONG_RANDOM_SECRET_KEY>'
os.environ['DJANGO_ALLOWED_HOSTS'] = '<DOMAIN>'
os.environ['DJANGO_CSRF_TRUSTED_ORIGINS'] = 'https://<DOMAIN>'
os.environ['DJANGO_HTTPS'] = 'True'
os.environ['DJANGO_DB_PATH'] = '/home/<YOUR_USERNAME>/BarberBook/db.sqlite3'
os.environ['DJANGO_STATIC_ROOT'] = '/home/<YOUR_USERNAME>/BarberBook/staticfiles'
os.environ['DJANGO_MEDIA_ROOT'] = '/home/<YOUR_USERNAME>/BarberBook/media'
os.environ['DJANGO_SETTINGS_MODULE'] = 'barberbook.settings'

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
```

`<LONG_RANDOM_SECRET_KEY>` quyidagi buyruq bilan yaratiladi:

```bash
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Natijani WSGI fayliga qo‘ying; uni GitHubga commit qilmang.
`<DOMAIN>` uchun faqat host nomini yozing, masalan
`<YOUR_USERNAME>.pythonanywhere.com`.

## 10. Static va media mapping

**Web > Static files** qismida qo‘shing:

| URL | Directory |
| --- | --- |
| `/static/` | `/home/<YOUR_USERNAME>/BarberBook/staticfiles` |
| `/media/` | `/home/<YOUR_USERNAME>/BarberBook/media` |

Media fayllar PythonAnywhere diskida saqlanadi. Mavjud rasm/fayllar ni GitHub bilan
uzatish yoki Files orqali ko‘chirish mumkin.

## 11. Reload va tekshiruv

Web sahifasining yuqorisidagi **Reload** tugmasini bosing. So‘ng:

```text
https://<DOMAIN>/
https://<DOMAIN>/admin/
```

Reloaddan keyin o‘zgarishlar bir necha soniyada ko‘rinishi mumkin.

## 12. Xatolarni bartaraf qilish

Loglar **Web** sahifasining pastki qismidagi linklarda:

- Error log
- Server log
- Access log

Bashdan ham topish mumkin:

```bash
ls -la /var/log
tail -n 100 /var/log/<YOUR_USERNAME>.pythonanywhere.com.error.log
tail -n 100 /var/log/<YOUR_USERNAME>.pythonanywhere.com.server.log
```

### ModuleNotFoundError

```bash
workon barberbook-venv
cd ~/BarberBook
pip install -r requirements.txt
python -c "import django, PIL"
```

Web virtualenv yo‘li `/home/<YOUR_USERNAME>/.virtualenvs/barberbook-venv` ga teng
ekanini tekshiring.

### DisallowedHost

`DJANGO_ALLOWED_HOSTS` ichiga `<DOMAIN>` hostini qo‘shing. `https://` qo‘silmaydi,
faqat `username.pythonanywhere.com`.

### CSRF verification failed

`DJANGO_CSRF_TRUSTED_ORIGINS=https://<DOMAIN>` va domainning aniq HTTP/HTTPS
formasi bir xil ekanini tekshiring.

### 500 Internal Server Error

Error logning oxirgi 100 qatorini ko‘ring, SQLite fayliga yozish huquqi borligini tekshiring:

```bash
ls -l ~/BarberBook/db.sqlite3
chmod 664 ~/BarberBook/db.sqlite3
chmod 775 ~/BarberBook
```

### Static fayllar chiqmasa

```bash
cd ~/BarberBook
workon barberbook-venv
python manage.py collectstatic --noinput
```

Web mapping `/static/ -> ~/BarberBook/staticfiles` ekanini tekshiring,
keyin **Reload** bosing. Template’da `{% static 'css/style.css' %}` ishlatilmoqda.

### Database xatolari

```bash
cd ~/BarberBook
workon barberbook-venv
python manage.py migrate --noinput
python manage.py check
ls -l db.sqlite3
```

Ma’lumotni yo‘qotmaydigan migrationlarni bajaring. `flush` va migration rollbackdan
ehtiyot bo‘ling.

### WSGI import xatolari

- `project_home` loyiha papkasining `manage.py` joylashgan papkaga to‘g‘ri yo‘llanayotganini tekshiring.
- `DJANGO_SETTINGS_MODULE=barberbook.settings` to‘g‘ri ekanini tekshiring.
- Virtualenv yo‘lini Web sahifasi bilan bir xil qiling.
- WSGI faylini saqlang, keyin Reload bosing.

### Rasm chiqmasa

- `/media/` mapping URL `/media/` bo‘lishi kerak.
- Directory `/home/<YOUR_USERNAME>/BarberBook/media` bo‘lishi kerak.
- `BarberProfile.profile_image` va `CustomerProfile.profile_image` uchun PIL o‘rnatilganini tekshiring.
- Model form uploadidan keyin upload papkasining yozuv huquqi borligini tekshiring.

## 13. Yakuniy checklist

Deploydan keyin quyidagilarni tekshiring:

- [ ] Bosh sahifa ochiladi.
- [ ] Yangi mijoz ro‘yxatdan o‘tadi.
- [ ] Yangi sartarosh ro‘yxatdan o‘tadi.
- [ ] Login va logout ishlaydi.
- [ ] Mijoz va sartarosh rollari to‘g‘ri panellarga yo‘naltiriladi.
- [ ] Mijoz sartarosh qidiradi.
- [ ] Sartarosh profili ochiladi.
- [ ] Xizmatlar va narxlar ko‘rinadi.
- [ ] Mijoz navbat band qiladi.
- [ ] Sartarosh navbatni tasdiqlaydi/rad etadi/bekor qiladi.
- [ ] Navbat holatlari to‘g‘ri yangilanadi.
- [ ] Profil rasmlari yuklanadi va ko‘rinadi.
- [ ] `/admin/` paneli ochiladi.
- [ ] Mobil ekranlarda navbar, jadval, booking va profil ko‘rinishi sinovdan o‘tadi.
- [ ] CSS va Bootstrap mobil desktopda yuklanadi.
- [ ] JS file input va session timeout ishlaydi.
