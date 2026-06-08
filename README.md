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
