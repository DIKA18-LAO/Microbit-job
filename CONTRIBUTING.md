# Panduan Kontribusi (`robot-microbit`)

Dokumen ini menetapkan standar alur kerja Git, penamaan branch, format pesan commit, dan prosedur *Pull Request* untuk pengembangan `robot-microbit`.

## 1. Strategi Branching

- `main`: Branch utama yang **selalu stabil** dan siap dijalankan di robot. Jangan melakukan *direct push* untuk fitur eksperimental.
- `feature/<nama-fitur>`: Branch pengembangan fitur baru (contoh: `feature/anti-windup`).
- `fix/<nama-bug>` atau `hotfix/<nama-masalah>`: Branch perbaikan bug atau perbaikan darurat keselamatan.

## 2. Konvensi Pesan Commit (*Conventional Commits*)

Gunakan format:

```text
<tipe>(<lingkup>): <deskripsi singkat dalam bahasa Indonesia atau Inggris>
```

| Tipe | Makna | Contoh |
| :--- | :--- | :--- |
| `feat` | Fitur baru | `feat(ctrl): tambah mekanisme anti-windup pada integrator PID` |
| `fix` | Perbaikan bug | `fix(fw): koreksi arah putaran motor kanan` |
| `tune` | Penyesuaian parameter | `tune(ctrl): kalibrasi Kp=18.0 Ki=0.5 Kd=6.0 untuk lintasan uji` |
| `refactor` | Perombakan kode tanpa ubah perilaku | `refactor(fw): pisahkan driver sensor ultrasonik` |
| `test` | Penambahan/perbaikan pengujian | `test(ctrl): tambah unit test anti-windup PID` |
| `docs` | Dokumentasi & skematik | `docs(hw): tambah tabel pinout header U16` |
| `ci` | Konfigurasi pipeline CI/CD | `ci(workflows): tambah workflow unit test GitHub Actions` |
| `chore` | Tugas pemeliharaan repositori | `chore(repo): inisialisasi struktur monorepo robot-microbit` |

Lingkup (*scope*) yang disarankan: `repo`, `hw`, `fw`, `ctrl`, `nav`, `perception`, `workflows`, `docs`.

## 3. Prosedur Pull Request & Code Review

1. Buat branch baru dari `main`:
   ```bash
   git switch -c feature/<nama-fitur>
   ```
2. Lakukan commit kecil yang koheren mengikuti *Conventional Commits*.
3. Pastikan semua unit test lolos secara lokal:
   ```bash
   python -m unittest discover -s firmware/tests -v
   ```
4. Push branch ke remote dan buka **Pull Request** ke branch `main`.
5. Pastikan seluruh pengecekan CI pada PR berstatus **hijau (lulus)**.
6. Minta minimal **1 rekan tim** untuk melakukan *code review*, terutama memeriksa:
   - Batas kecepatan/PWM motor dan saturasi keluaran PID
   - Jalur keselamatan *obstacle stop* (sensor ultrasonik + buzzer + LED merah)
   - Kesesuaian pinout dengan skematik EasyEDA di `hardware/`
7. Merge ke `main` setelah disetujui.
