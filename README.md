# Product & Service Data Validator

Ushbu loyiha mahsulot va servis ma'lumotlarining xususiyatlarini **JSON** ko'rinishida tartibli yig'ish hamda ularning to'g'riligini avtomatlashtirilgan tarzda tekshirish uchun ishlab chiqilgan.

---

## 🚀 Asosiy imkoniyatlar (`validator.py`)

`scripts/validator.py` skripti orqali quyidagi amallarni bajarish mumkin:

* **Sintaksis nazorati:** JSON fayllarining sintaktik jihatdan to'g'riligini tekshirish.
* **Sxema mosligi (JSON Schema):** Ma'lumotlar tarkibi belgilangan qolip va majburiy xususiyatlarga mos kelishini tekshirish.
* **Real vaqt rejiimi:** Ma'lumotlarni yig'ish jarayonida fayllarni real vaqtda (on-the-fly) nazorat qilib borish.

> ⚠️ **Muhim eslatma:** JSON sxemasiga mos kelmaydigan yoki xatoligi bor ma'lumotlar avtomatik ravishda saqlanmaydi (tizim xatolik aniqlasa, o'zgarishlarni bekor qiladi).

---

## 🛠 Ishga tushirish va buyruqlar

Loyihada skriptni ehtiyojga qarab bir nechta rejimda ishga tushirish mumkin:

### 1. Barcha fayllarni bir marta tekshirish
Loyiha ichidagi barcha JSON fayllarini yoppasiga tekshirish uchun:
```bash
python3 scripts/validator.py
```
### 2. Faqat bitta aniq faylni tekshirish
Muayyan bir fayldagi o'zgarishlarni tekshirish uchun --file kalitidan foydalaning:
```bash
python3 scripts/validator.py --file dataset/kitob.json
```
### 3. Real vaqtda kuzatish va avto-revert rejimi
Fayllardagi o'zgarishlarni doimiy kuzatib borish va xatolik monitoringi uchun:
```bash
python3 scripts/validator.py --watch
```

---

## 🔎 Sxema tuzilmasini ko'rish (`inspect_schema.py`)

`scripts/inspect_schema.py` skripti orqali sxema fayllaridagi toifalar ro'yxatini va har bir toifaning mahsulot strukturasini **daraxt ko'rinishida** vizual ko'rish mumkin.

### 1. Barcha toifalar ro'yxatini ko'rish
Sxema faylidagi mavjud toifalarni chiqarish uchun:
```bash
python3 scripts/inspect_schema.py elektronika
```

### 2. Ma'lum bir toifaning strukturasini ko'rish
Masalan, **Smartphones** toifasi qanday maydonlardan iboratligini bilish uchun:
```bash
python3 scripts/inspect_schema.py elektronika "Smartphones"
```
Bu buyruq toifaga tegishli barcha maydonlarni (brand, model, specs va h.k.), ularning turlarini, majburiy yoki ixtiyoriyligini hamda joylashgan o'rnini daraxt shaklida chiqaradi.

> 💡 **Maslahat:** Toifa nomini to'liq yozmasangiz ham, qisman mos kelgan natijalar ko'rsatiladi. Masalan, `"Gaming"` yozilsa, barcha gaming toifalari (Gaming consoles, Gaming mice, ...) taklif qilinadi.

---

## 🔒 Git Pre-Push Hook (Schema Tekshiruvi)

Loyihada `pre-push` git hook o'rnatilgan. Bu hook `git push` buyrug'i berilganda **avtomatik** ishga tushadi va barcha `dataset/*.json` fayllarini mos `schema/*.json` fayllariga tekshiradi.

### Qanday ishlaydi?
- **Push qilishdan oldin** barcha dataset fayllari schemaga tekshiriladi
- Agar biror fayl schemaga **mos kelmasa** — push **to'xtatiladi** ❌
- Barcha fayllar to'g'ri bo'lsa — push davom etadi ✅

### Hook o'rnatish
Yangi klonlangan repoda hookni o'rnatish uchun:
```bash
python3 scripts/install_hooks.py
```

### Tekshiruvni chetlab o'tish
Zarur holatlarda hookni vaqtincha o'tkazib yuborish mumkin:
```bash
git push --no-verify
```
