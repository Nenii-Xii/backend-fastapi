import json
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(
    title="Backend Dashboard Perpustakaan",
    description=(
        "REST API berbasis FastAPI untuk mengelola koleksi dan stok buku perpustakaan "
        "(UTS Web Application Development - Soal A)."
    ),
    version="1.0.0",
)

# 1. Aktifkan CORS agar frontend Vue lokal (port 5173) bisa memanggil backend tanpa diblokir browser
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 2. Skema Pydantic untuk validasi request dan response
class BukuIn(BaseModel):
    judul: str = Field(..., min_length=1, description="Judul buku")
    penulis: str = Field(..., min_length=1, description="Nama penulis buku")
    kategori: str = Field(..., min_length=1, description="Kategori atau genre buku")
    stok: int = Field(..., ge=0, description="Jumlah stok buku (wajib angka >= 0)")


class BukuOut(BaseModel):
    id: int
    judul: str
    penulis: str
    kategori: str
    stok: int


class StokUpdate(BaseModel):
    stok: int = Field(..., ge=0, description="Jumlah stok baru (wajib angka >= 0)")


# 3. Load data awal (seed) dari file books.json ke list Python in-memory saat server pertama jalan
SEED_FILE = Path(__file__).parent / "books.json"


def load_seed_data() -> List[dict]:
    if SEED_FILE.exists():
        with open(SEED_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    return []


books_db: List[dict] = load_seed_data()


# 4. Endpoint REST
@app.get("/", tags=["Root"], summary="Cek status server")
def baca_root():
    return {
        "pesan": "Backend FastAPI Dashboard Perpustakaan berjalan",
        "total_buku_awal": len(books_db),
    }


@app.get(
    "/books",
    tags=["Books"],
    response_model=List[BukuOut],
    summary="Ambil semua daftar buku",
    description=(
        "Mengembalikan seluruh data buku dari list in-memory. "
        "Opsional: gunakan query parameter q untuk menyaring berdasarkan judul atau penulis."
    ),
)
def baca_semua_buku(q: Optional[str] = None):
    if q:
        kata_kunci = q.lower()
        return [
            b
            for b in books_db
            if kata_kunci in b["judul"].lower()
            or kata_kunci in b["penulis"].lower()
        ]
    return books_db


@app.get(
    "/books/{book_id}",
    tags=["Books"],
    response_model=BukuOut,
    summary="Ambil detail satu buku",
    description="Mengembalikan data satu buku berdasarkan ID, atau 404 jika tidak ditemukan.",
)
def baca_satu_buku(book_id: int):
    for buku in books_db:
        if buku["id"] == book_id:
            return buku
    raise HTTPException(status_code=404, detail="Buku tidak ditemukan")


@app.post(
    "/books",
    status_code=201,
    tags=["Books"],
    response_model=BukuOut,
    summary="Tambah buku baru",
    description="Menerima data buku baru dengan validasi Pydantic lalu menyimpannya ke dalam list.",
)
def tambah_buku(buku: BukuIn):
    id_baru = max((b["id"] for b in books_db), default=0) + 1
    buku_baru = {
        "id": id_baru,
        **buku.model_dump(),
    }
    books_db.append(buku_baru)
    return buku_baru


@app.put(
    "/books/{book_id}",
    tags=["Books"],
    response_model=BukuOut,
    summary="Update stok buku (Fitur Bonus)",
    description="Memperbarui jumlah stok buku berdasarkan ID.",
)
def update_stok_buku(book_id: int, payload: StokUpdate):
    for buku in books_db:
        if buku["id"] == book_id:
            buku["stok"] = payload.stok
            return buku
    raise HTTPException(status_code=404, detail="Buku tidak ditemukan")


@app.delete(
    "/books/{book_id}",
    tags=["Books"],
    summary="Hapus buku",
    description="Menghapus satu data buku berdasarkan ID.",
)
def hapus_buku(book_id: int):
    for index, buku in enumerate(books_db):
        if buku["id"] == book_id:
            buku_terhapus = books_db.pop(index)
            return {
                "pesan": "Buku berhasil dihapus",
                "data": buku_terhapus,
            }
    raise HTTPException(status_code=404, detail="Buku tidak ditemukan")