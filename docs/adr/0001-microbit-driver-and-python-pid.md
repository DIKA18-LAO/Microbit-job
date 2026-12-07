# ADR 0001: Struktur Monorepo, Micro:bit Driver Module, dan PID Berbasis Python

- **Status**: Accepted
- **Tanggal**: 2026-12-07
- **Penulis**: DIKA18-LAO

## Konteks

Proyek praktikum `robot-microbit` membutuhkan dokumentasi menyeluruh dari lapisan perangkat keras hingga otomasi CI/CD sesuai Modul *Version Control System dan DevOps untuk Robotika*. Robot menggunakan papan **BBC micro:bit** dengan **Micro:bit Driver Module** sesuai skematik EasyEDA (`Sheet_1` Rev 1.0).

## Keputusan

1. **Struktur Monorepo**: Seluruh artefak (`hardware/`, `firmware/`, `ros2_ws/src/`, `docker/`, `docs/`, `.github/workflows/`) disimpan dalam satu repositori agar sinkronisasi versi antar lapisan terjamin dalam satu commit.
2. **Pemetaan Pin Mengacu Skematik EasyEDA**: Seluruh konstanta pin di `firmware/config.py` dan `ros2_ws/src/robot_perception/config/sensor_config.yaml` dikunci mengacu pada header 14-pin `U16` (`P0-P2` Line IR, `P8` Buzzer, `P12/P13/P16` LED RGB, `P14/P15` Ultrasonik).
3. **Implementasi PID dalam Python Portabel**: Algoritma PID ditulis dalam Python murni tanpa dependensi eksternal sehingga dapat dijalankan pada MicroPython micro:bit maupun diuji secara langsung (*native unit test*) oleh pipeline CI GitHub Actions di Linux.

## Konsekuensi

- **Positif**: Unit test PID dan logika keselamatan dapat dijalankan otomatis pada setiap *push* dan *Pull Request* tanpa memerlukan papan micro:bit fisik di runner cloud.
- **Catatan**: Pengujian perangkat keras nyata (*HIL*) tetap dilakukan secara terpisah dengan papan micro:bit dan catu daya baterai `TP4056 + DIP1` sebelum pengoperasian di lintasan.
