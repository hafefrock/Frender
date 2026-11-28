# Frender

Repo untuk merender animasi berbasis kode menjadi video MP4 di GitHub Actions. Kode animasi ditulis (dibantu AI), ditempel ke repo ini, lalu GitHub yang merendernya. Semua bisa dikerjakan dari HP lewat browser.

## Cara pakai sehari-hari

1. Minta AI membuat kode animasi (ceritanya, gayanya, durasinya, dan mesinnya).
2. Di folder `anim/`, hapus file `scene.*` yang lama, lalu buat file baru dengan nama sesuai mesin (lihat tabel). Atau buka file yang sudah ada dan ganti isinya kalau mesinnya sama.
3. Tempel kode, lalu ketuk **Commit changes** dua kali.
4. Render berjalan otomatis. Buka tab **Actions**, pilih run paling atas, tunggu tanda centang hijau.
5. Di halaman run itu, gulir ke bagian **Artifacts**, unduh `video-...`. File berupa ZIP berisi `video.mp4`. Buka ZIP-nya lewat aplikasi File di HP.

Merender tanpa mengubah kode: tab **Actions**, pilih **Render**, ketuk **Run workflow**.

## Aturan penting

- Di folder `anim/` hanya boleh ada **satu** file `scene.*`.
- **Baris pertama** file harus menyebut mesinnya, misalnya `// engine: remotion`.
- Kalau baris pertama hilang atau salah, render berhenti dan log menampilkan daftar mesin yang tersedia.
- Render hanya jalan otomatis saat folder `anim/` berubah.
- Contoh siap salin untuk tiap mesin ada di folder `contoh/`. Folder itu tidak memicu render.

## Mesin yang tersedia

| Mesin | Nama file | Baris pertama | Cocok untuk |
|-------|-----------|---------------|-------------|
| Remotion | `anim/scene.jsx` | `// engine: remotion` | Kartun 2D, motion graphics, teks |
| Canvas | `anim/scene.html` | `<!-- engine: canvas -->` | Animasi Canvas 2D buatan sendiri |
| Manim | `anim/scene.py` | `# engine: manim` | Penjelasan, bentuk, matematika |
| Pillow | `anim/scene.py` | `# engine: pillow` | Pixel art, stop motion, gambar per frame |
| Blender | `anim/scene.py` | `# engine: blender` | 3D sederhana (CPU, resolusi kecil) |

Menambah mesin baru: cukup tambah file `engines/<nama>.sh` yang membuat `out/video.mp4`. Tidak perlu mengubah workflow.

### Format tiap mesin

- **Remotion:** `export default function Scene()`, opsional `export const config = {durationInFrames, fps, width, height}` (bawaan 150 frame, 30 fps, 720x1280).
- **Canvas:** halaman HTML dengan `<canvas id="c">`, mengisi `window.FPS`, `window.DURATION`, dan fungsi `window.renderFrame(t)` (t dalam detik) yang menggambar secara deterministik.
- **Manim:** kelas `Main(Scene)` dengan `construct`. Tanpa LaTeX (jangan pakai `MathTex`/`Tex`).
- **Pillow:** `W, H, FPS, FRAMES` dan fungsi `frame(i)` yang mengembalikan gambar PIL.
- **Blender:** membuat adegan dengan `bpy`, mengisi `scene.render.filepath = os.environ["FRAMES_DIR"] + "/"`, lalu `bpy.ops.render.render(animation=True)`. Pakai 24 fps.

## Struktur repo

```
anim/scene.*            kode animasi (satu file saja)
contoh/                 contoh siap salin tiap mesin
engines/run.sh          pembaca baris pertama dan pemilih mesin
engines/<mesin>.sh      skrip render tiap mesin
remotion-template/      proyek Remotion dasar
.github/workflows/render.yml   workflow render otomatis
```

## Batasan

- Hanya runner standar GitHub (gratis di repo publik, tanpa GPU). Jangan pilih runner "larger", karena berbayar.
- Satu job maksimal 6 jam. Cerita panjang sebaiknya dipecah per adegan.
- Hasil di Artifacts disimpan sesuai pengaturan masa simpan (saat ini 30 hari). Unduh sebelum kedaluwarsa.
- Repo ini publik: kode dan hasilnya bisa dilihat orang lain.
- Canvas dengan WebGL (three.js) lambat di CPU dan perlu `preserveDrawingBuffer: true`.
- Mesin Canvas, Manim, Pillow, dan Blender baru ditambahkan dan belum diuji. Kalau gagal, salin error dari log ke AI.

## Kalau render gagal

1. Buka tab **Actions**, pilih run yang bertanda silang merah.
2. Buka langkah yang gagal, salin pesan error-nya.
3. Kirim pesan itu ke AI untuk diperbaiki, lalu tempel kode perbaikannya.
