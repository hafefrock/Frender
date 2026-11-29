# Rig Frocks 2D — hierarkis

Rig ini menggunakan 13 PNG asli dari folder `assets/` dan tidak mengubah desain karakter.

## Arsitektur sendi

- Torso menjadi root.
- Kepala, bahu/lengan, dan pinggul menempel pada torso.
- Tangan mengikuti rotasi lengan atas melalui sendi siku.
- Paha mengikuti pinggul; tulang kering mengikuti lutut; sepatu mengikuti pergelangan kaki.
- Transformasi sendi dihitung lebih dulu secara hierarkis, kemudian gambar disusun berdasarkan urutan layer.
- Rotasi memakai affine transform dengan bounding box yang diperluas agar PNG tidak terpotong saat bergerak.

## File

- `articulated_frocks.py` — implementasi rig dan konfigurasi sendi.
- `preview_articulated.py` — membuat enam pose diagnostik dan contact sheet.
- `test_articulated_frocks.py` — tes pemuatan aset, rendering, dan pewarisan rotasi.
- `previews/` — hasil preview dari GitHub Actions (tersimpan sebagai artifact, bukan source).

## Menjalankan lokal

Dari root repo:

```bash
python -m pip install pillow
python -m unittest rig.test_articulated_frocks -v
python -m rig.preview_articulated
```

Hasil ada di `rig/previews/`.

## Kalibrasi

Posisi awal bersumber dari komposisi 1536×2730 yang sudah dipakai di `anim/scene.py`, lalu diberi offset horizontal pada kanvas rig 1920×2730 agar pose lengan terbuka tidak terpotong. Pivot dan titik attachment adalah kalibrasi awal berbasis bentuk PNG. Periksa pose diagnostik sebelum mengubah angka di `SKELETON`. Jika celah masih tampak pada pose ekstrem, sesuaikan `parent_anchor` atau `pivot` pada bagian terkait; jangan menambal dengan mengubah JSON rig lama.

## Cakupan saat ini

Rig ini memperbaiki hubungan gerak antar-potongan (hierarki bahu-siku dan pinggul-lutut-pergelangan). PNG sumber tidak memiliki mesh deformasi, jadi bagian yang membengkok tetap berupa cut-out yang berotasi. Kontrol ekspresi/mata dan deformasi mesh adalah pengembangan terpisah.
