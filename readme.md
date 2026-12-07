# Backend API — Mini Dashboard Perpustakaan (UTS)

REST API berbasis **FastAPI** untuk mengelola data koleksi dan stok buku perpustakaan (Studi Kasus Soal A — NIM Ganjil).

## Fitur Utama
- **Seed Data Otomatis:** Memuat 22 data buku awal dari `books.json` ke dalam list Python *in-memory* saat server pertama kali dijalankan.
- **CRUD Endpoint Lengkap:**
  - `GET /books` — Mengambil seluruh daftar buku (mendukung pencarian query `?q=`).
  - `GET /books/{book_id}` — Mengambil detail satu buku berdasarkan ID.
  - `POST /books` — Menambahkan buku baru dengan validasi skema Pydantic.
  - `PUT /books/{book_id}` — Memperbarui jumlah stok buku berdasarkan ID *(Fitur Bonus)*.
  - `DELETE /books/{book_id}` — Menghapus buku berdasarkan ID.
- **CORS Aktif:** Mengizinkan akses dari aplikasi frontend Vue lokal (`http://localhost:5173`).

## Cara Menjalankan Backend
1. Buka terminal di folder `backend-fastapi` dan aktifkan *virtual environment*:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   
   uvicorn main:app --reload