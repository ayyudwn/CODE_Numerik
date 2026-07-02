# Catatan Revisi Project

## Perbaikan matematis

1. Operasi eliminasi diubah dari `float` menjadi `fractions.Fraction` agar bilangan rasional dihitung secara eksak.
2. Eliminasi Gauss menggunakan:
   - partial pivoting,
   - eliminasi maju,
   - bentuk eselon baris (REF),
   - substitusi balik.
3. Eliminasi Gauss-Jordan menggunakan:
   - partial pivoting,
   - normalisasi pivot,
   - eliminasi elemen di atas dan di bawah pivot,
   - bentuk eselon baris terreduksi (RREF).
4. Jenis solusi ditentukan berdasarkan rank matriks:
   - solusi unik,
   - tidak ada solusi,
   - tak hingga banyak solusi.
5. Ditambahkan determinan eksak, variabel bebas, solusi parametrik, dan verifikasi `Ax=b`.
6. Nilai sangat kecil yang bukan nol tidak lagi keliru dianggap nol.

## Perbaikan validasi

- Menolak input kosong dan format tidak valid.
- Mendukung desimal Indonesia (`1,5`) dan pecahan (`3/4`).
- `nan`, `inf`, dan pecahan dengan penyebut nol otomatis ditolak.
- Hasil lama otomatis dihapus saat input atau metode berubah.

## Perbaikan antarmuka

- Informasi metode yang digunakan ditampilkan secara eksplisit.
- Hasil dibagi menjadi tab Ringkasan, Langkah Perhitungan, dan Verifikasi.
- Preview tidak lagi mengganti sel kosong atau salah menjadi angka nol.
- Ditambahkan contoh pengujian untuk setiap jenis solusi.
- Tabel matriks dapat digeser horizontal pada layar sempit.

## Kesiapan deploy

- `requirements.txt` sudah diisi dan dipatok ke Streamlit 1.58.0.
- Ditambahkan `.streamlit/config.toml`.
- Ditambahkan `.gitignore`, `README.md`, dan automated tests.
- Folder cache dan metadata Git lokal tidak disertakan pada paket hasil akhir.
