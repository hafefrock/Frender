# Frender — Godot Engine

Proyek Godot 4 ini adalah mesin render tambahan, terpisah dari pipeline Blender.

## Render lokal

Pasang Godot 4.4.1 (editor build), FFmpeg, dan Xvfb bila berjalan di Linux tanpa display.

```bash
chmod +x engines/godot.sh
GODOT_BIN=godot engines/godot.sh
```

Default: 720×1280, 24 FPS, 360 frame (15 detik). Godot Movie Maker menulis AVI; FFmpeg mengonversinya menjadi MP4.

## Output

- `artifacts/frocks-godot.avi` — file antara.
- `artifacts/frocks-godot.mp4` — hasil akhir.

Karakter pada demo awal dibangun secara prosedural dari mesh Godot. Integrasi model Frocks final (GLB) dapat dilakukan sebagai tahap berikutnya; pipeline ini tidak mengklaim bahwa demo prosedural sudah identik dengan model final.
