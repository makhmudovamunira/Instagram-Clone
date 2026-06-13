# 📸 Instagram Clone API (Django Rest Framework)

Bu loyiha Instagram’ning backend qismi sifatida ishlab chiqilgan bo‘lib, Django Rest Framework yordamida RESTful API shaklida qurilgan. Loyiha real Instagram funksiyalariga o‘xshash tizimni backend darajasida amalga oshiradi.

---

## 🚀 Texnologiyalar

- Python 3.x
- Django
- Django Rest Framework (DRF)
- SimpleJWT (Authentication)
- PostgreSQL / SQLite
- Django ORM

---

## 🔐 Autentifikatsiya tizimi

Loyihada JWT (JSON Web Token) asosida xavfsiz autentifikatsiya tizimi yaratilgan.

Foydalanuvchi quyidagi imkoniyatlarga ega:

- Ro‘yxatdan o‘tish (Register)
- Tizimga kirish (Login)
- JWT token orqali autentifikatsiya
- Logout (tokenni invalid qilish)

---

## 📦 Asosiy funksiyalar

### 👤 User tizimi
- User registration & login

### 📝 Post tizimi
- Post yaratish
- Postlarni ko‘rish (list / detail)
- Postni tahrirlash va o‘chirish
- Postda quyidagilar mavjud:
  - Title (sarlavha)
  - Content (matn)
  - Image (rasm)
  - Category (bo‘lim)
  - Tags (teglar)

### ❤️ Like tizimi
- Postga like bosish
- Like olib tashlash

### 💬 Comment tizimi
- Postga izoh yozish
- Kommentlarni ko‘rish
- Kommentni o‘chirish

---

## 📡 API Endpointlar

### 🔐 Auth
