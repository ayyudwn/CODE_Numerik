# The Eliminators

Aplikasi web berbasis Streamlit untuk menyelesaikan Sistem Persamaan Linear menggunakan:

- Eliminasi Gauss dengan partial pivoting dan substitusi balik.
- Eliminasi Gauss-Jordan hingga Reduced Row Echelon Form (RREF).

## Keunggulan versi revisi

- Menggunakan `fractions.Fraction` sehingga operasi bilangan rasional dilakukan secara eksak.
- Mendukung bilangan bulat, desimal titik/koma, dan pecahan seperti `3/4`.
- Menampilkan setiap Operasi Baris Elementer.
- Mengklasifikasikan solusi menggunakan rank matriks:
  - solusi unik,
  - tidak ada solusi,
  - tak hingga banyak solusi.
- Menampilkan determinan, variabel bebas, solusi parametrik, dan verifikasi `Ax = b`.
- Mencegah hasil lama tetap tampil setelah input berubah.

## Menjalankan aplikasi

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Menjalankan pengujian

```powershell
python -m unittest discover -s tests -v
```

## Struktur utama

```text
algorithms/
  common.py
  gauss.py
  gauss_jordan.py
components/
  formatting.py
  header.py
  matrix_input.py
  result.py
  sidebar.py
  state.py
  summary.py
  validation.py
assets/
  style.css
tests/
  test_algorithms.py
app.py
requirements.txt
```

## Dasar matematis

Klasifikasi jenis solusi mengikuti hubungan rank matriks koefisien dan matriks augmented:

- `rank(A) = rank([A|b]) = n` → satu solusi unik.
- `rank(A) < rank([A|b])` → tidak ada solusi.
- `rank(A) = rank([A|b]) < n` → tak hingga banyak solusi.
