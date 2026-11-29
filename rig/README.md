# Rig Frocks — perbaikan sambungan

Modul `frocks_rig.py` menyusun 13 PNG asli dari folder `assets/` menjadi karakter berlapis.

## Apa yang diperbaiki

- Pivot per bagian tubuh agar rotasi terjadi di area sendi, bukan di tengah potongan.
- Urutan layer agar pangkal paha tertutup pelvis, bahu tertutup torso, dan pergelangan kaki tertutup sepatu.
- Sedikit pembesaran pada tepi bagian yang bertemu untuk mengurangi garis celah saat bergerak.
- Rotasi menggunakan transformasi affine dengan bounding box baru agar bagian PNG tidak terpotong ketika diputar.

Aset PNG asli tidak diubah.

## Preview pose

Jalankan dari root repository:

```bash
python rig/preview.py
```

Hasil akan ditulis ke `rig/previews/`, termasuk pose netral, lengan terangkat, siku ditekuk, kepala menoleh, lutut ditekuk, dan pose gabungan.

## Catatan kalibrasi

Koordinat posisi bagian mengikuti komposisi sheet yang sebelumnya dipakai Scene 1. Nilai pivot awal ditentukan dari bentuk visual potongan PNG dan perlu diperiksa melalui hasil preview. Jika satu sendi masih tampak renggang atau bergeser, sesuaikan nilai `pivot_ratio` dan koordinat bagian di `PARTS`; jangan mengubah desain karakter atau menggambar ulang aset secara acak.

Modul ini adalah fondasi rig cut-out 2D. Ekspresi wajah, mata, deformasi mesh, dan kontrol jari merupakan tahap terpisah.
