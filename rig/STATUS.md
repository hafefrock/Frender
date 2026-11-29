# Status rig Frocks

**Implementasi aktif:** `articulated_frocks.py`

`frocks_rig.py` adalah lapisan kompatibilitas dan meneruskan import lama ke implementasi hierarkis. Jangan menambahkan sistem pivot independen di file tersebut.

## Hasil validasi visual

Preview dari GitHub Actions mencakup:
- pose netral,
- kedua lengan terangkat,
- siku menekuk,
- kepala menoleh,
- lutut menekuk,
- pose gabungan.

Kanvas preview 1920×2730 agar tangan tidak terpotong ketika lengan dibuka.

## Batasan yang masih berlaku

Aset sumber berupa PNG cut-out. Rig ini menghubungkan rotasi antarbagian dengan pivot hierarkis dan overlap, tetapi belum melakukan mesh deformation atau menggambar ulang bagian yang tersembunyi. Karena itu, gerakan ekstrem tetap perlu ditinjau secara visual. Kontrol mata/ekspresi belum termasuk dalam aset sumber dan belum diimplementasikan.
