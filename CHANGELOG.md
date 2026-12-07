# Changelog

Semua perubahan penting pada proyek `robot-microbit` dicatat dalam berkas ini.
Format mengacu pada [Keep a Changelog](https://keepachangelog.com/id/1.0.0/) dan [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Mekanisme *anti-windup* pada integrator PID (`feature/anti-windup`).
- Workflow CI GitHub Actions (`.github/workflows/robot-ci.yml`) untuk validasi sintaks, konfigurasi, dan unit test otomatis.

## [0.1.0] - 2026-12-07

### Added
- Struktur monorepo `robot-microbit` lengkap (`hardware/`, `firmware/`, `ros2_ws/src/`, `docker/`, `docs/`, `.github/workflows/`), termasuk `.gitignore` dan `.gitattributes` (Git LFS).
- Dokumentasi perangkat keras berdasarkan skematik EasyEDA (`Sheet_1` Rev 1.0): pemetaan pin 14-pin `MICROBIT DRIVER HDR` (`U16`), `TP4056` (`U2`), `LINE IR` 3-channel (`P0-P2`), `BUZZER1` (`P8`), `ULTRASONIK` (`P14-P15`), dan `LED RGB 5mm` (`P12, P13, P16`).
- Implementasi driver module Micro:bit dan pengendali PID dasar berbasis Python (`firmware/pid_controller.py`, `firmware/microbit_driver.py`, `firmware/main.py`).
- Deskripsi URDF robot micro:bit dan konfigurasi parameter YAML pada `ros2_ws/src/`.
- Unit test pengendali PID, kalkulasi error garis 3-channel IR, dan keselamatan *obstacle stop*.
