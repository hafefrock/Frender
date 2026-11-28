# Frender

Repo untuk merender animasi berbasis kode menjadi video MP4 di GitHub Actions. Kode animasi ditulis (dibantu AI), ditempel ke repo ini, lalu GitHub yang merendernya. Semua bisa dikerjakan dari HP lewat browser.

## Cara pakai sehari-hari

1. Minta AI membuat kode animasi (ceritanya, gayanya, durasinya).
2. Buka file `anim/scene.jsx` di repo ini, ketuk ikon pensil (Edit this file).
3. Hapus seluruh isi lama, tempel kode baru, lalu ketuk **Commit changes** dua kali.
4. Render berjalan otomatis. Buka tab **Actions**, pilih run paling atas, tunggu sampai tanda centang hijau.
5. Di halaman run itu, gulir ke bagian **Artifacts**, unduh `video-...`. File berupa ZIP berisi `video.mp4`. Buka ZIP-nya lewat aplikasi File di HP.

Untuk merender tanpa mengubah kode: tab **Actions**, pilih **Render**, ketuk **Run workflow**.

## Aturan penting

- Di folder `anim/` hanya boleh ada **satu** file `scene.*`. Kalau ganti mesin (misalnya dari Remotion ke Blender), hapus file lama dulu.
- **Baris pertama** file harus menyebut mesinnya:
  - `// engine: remotion` untuk `anim/scene.jsx`
  - `# engine: blender` untuk `anim/scene.py`
- Kalau baris pertama hilang atau salah, render berhenti dengan pesan jelas di log.
- Render hanya jalan otomatis saat ada perubahan di folder `anim/`. Perubahan file lain tidak memicu render.

## Mesin yang tersedia

| Mesin | File | Baris pertama | Cocok untuk |
|-------|------|---------------|-------------|
| Remotion | `anim/scene.jsx` | `// engine: remotion` | Kartun 2D, motion graphics, teks |
| Blender | `anim/scene.py` | `# engine: blender` | 3D sederhana atau cel-shaded |

Mesin lain (Godot dan lainnya) bisa ditambahkan nanti di folder `engines/`.

### Format kode Remotion

File `anim/scene.jsx` harus punya:

- baris pertama `// engine: remotion`
- `export const config = {durationInFrames, fps, width, height}` (opsional; bawaan 150 frame, 30 fps, 720x1280)
- `export default function Scene() {...}` sebagai komponen animasinya

Contoh sudah ada di `anim/scene.jsx`.

### Format kode Blender

File `anim/scene.py` harus:

- diawali `# engine: blender`
- membuat adegan dengan `bpy`
- menyimpan frame ke folder dari variabel lingkungan `FRAMES_DIR` (dengan `scene.render.filepath = os.environ["FRAMES_DIR"] + "/"`), lalu memanggil `bpy.ops.render.render(animation=True)`
- memakai 24 fps (variabel `FPS`)

Frame disusun jadi MP4 oleh FFmpeg setelahnya. Mesin Blender belum diuji.

## Struktur repo

```
anim/scene.*            kode animasi (satu file saja)
engines/remotion.sh     skrip render Remotion
engines/blender.sh      skrip render Blender
remotion-template/      proyek Remotion dasar
.github/workflows/render.yml   workflow render otomatis
```

## Batasan

- Hanya runner standar GitHub (gratis di repo publik, tanpa GPU). Jangan pilih runner "larger", karena berbayar.
- Satu job maksimal 6 jam. Cerita panjang sebaiknya dipecah per adegan.
- Hasil di Artifacts disimpan sesuai pengaturan masa simpan (saat ini 30 hari). Unduh sebelum kedaluwarsa.
- Repo ini publik: kode dan hasilnya bisa dilihat orang lain.

## Kalau render gagal

1. Buka tab **Actions**, pilih run yang bertanda silang merah.
2. Buka langkah yang gagal, salin pesan error-nya.
3. Kirim pesan itu ke AI untuk diperbaiki, lalu tempel kode perbaikannya.
