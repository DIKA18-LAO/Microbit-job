# robot-microbit

Repositori monorepo untuk pengembangan **Robot Micro:bit** (*Line Follower & Obstacle Avoidance*) berbasis **BBC micro:bit** dan **Micro:bit Driver Module**, disusun mengikuti standar *Version Control System* dan *CI/CD* untuk Robotika.

## Arsitektur Sistem (4 Lapisan)

| Lapisan | Komponen pada `robot-microbit` | Lokasi Repositori |
| :--- | :--- | :--- |
| **Hardware** | BBC micro:bit, Micro:bit Driver Module (Header `U16`), TP4056 (`U2`), Baterai (`U3`), Saklar `DIP1`, Sensor Line IR 3-ch (`U6`), Ultrasonik (`U14`), Buzzer (`BUZZER1`), LED RGB 5mm | [`hardware/`](hardware/), [`docs/hardware/`](docs/hardware/) |
| **Low Level Control** | Firmware Python/MicroPython: Driver modul motor & sensor, pengendali PID kecepatan/posisi garis, fitur keselamatan *obstacle stop* | [`firmware/`](firmware/) |
| **Mid Level Control** | Deskripsi robot (URDF), parameter kendali (`pid_params.yaml`), dan konfigurasi navigasi (`nav_params.yaml`) | [`ros2_ws/src/`](ros2_ws/src/) |
| **High Level Control** | Konfigurasi persepsi sensor (IR & Ultrasonik) dan integrasi otomasi CI/CD | [`ros2_ws/src/robot_perception/`](ros2_ws/src/robot_perception/), [`.github/workflows/`](.github/workflows/) |

## Ringkasan Pemetaan Pin (Acuan Skematik EasyEDA `Sheet_1` Rev 1.0)

| Pin Header `U16` | Pin Micro:bit | Perangkat Terhubung | Fungsi |
| :---: | :---: | :--- | :--- |
| 1 | `P0` | `U6` LINE IR (Pin 1) | Sensor garis IR Kiri |
| 2 | `P1` | `U6` LINE IR (Pin 2) | Sensor garis IR Tengah |
| 3 | `P2` | `U6` LINE IR (Pin 3) | Sensor garis IR Kanan |
| 4 | `P8` | `BUZZER1` (Pin 1 / `+`) | Buzzer alarm & indikator keselamatan |
| 5 | `P12` | LED RGB 5mm (Merah, via 220Ω) | Indikator status Error / Obstacle Stop |
| 6 | `P13` | LED RGB 5mm (Hijau, via 220Ω) | Indikator status Normal / Line Tracking |
| 7 | `P14` | `U14` ULTRASONIK (Pin 2) | Pin Trigger sensor jarak ultrasonik |
| 8 | `P15` | `U14` ULTRASONIK (Pin 3) | Pin Echo sensor jarak ultrasonik |
| 9 | `P16` | LED RGB 5mm (Biru, via 220Ω) | Indikator status Standby / Kalibrasi |
| 12 | `GND` | Common Ground | Ground sistem |
| 13 | `3.3V` | `U6` LINE IR (Pin 4) | Catu daya logika 3.3V |
| 14 | `5V` | `U14` ULTRASONIK (Pin 1) | Catu daya 5V |

Sistem daya utama menggunakan modul pengisi daya **TP4056 (`U2`)** yang terhubung ke baterai (**`U3`**), dengan saklar daya **`DIP1`** menuju **`VINDRV`** dan konektor daya driver motor **`U10` (`VCC DRV`)**. Detail lengkap tersedia di [`hardware/pinout.md`](hardware/pinout.md).

## Struktur Monorepo

```text
robot-microbit/
├── hardware/                 # Skematik EasyEDA, pinout, BOM
├── firmware/                 # Low level: Micro:bit Driver & PID Controller (Python)
│   └── tests/                # Unit test PID & keselamatan
├── ros2_ws/src/
│   ├── robot_description/    # URDF deskripsi kinematika robot micro:bit
│   ├── robot_control/        # Parameter kendali PID (YAML)
│   ├── robot_navigation/     # Parameter navigasi & batas kecepatan
│   └── robot_perception/     # Konfigurasi sensor IR & ultrasonik
├── docker/                   # Lingkungan build & test reproducible
├── docs/                     # Arsitektur, ADR, panduan wiring
└── .github/workflows/        # Pipeline CI/CD GitHub Actions
```

## Cara Menjalankan Unit Test & Simulasi Lokal

Pastikan **Python 3.10+** sudah terpasang.

```bash
# Jalankan seluruh unit test PID dan driver
python -m unittest discover -s firmware/tests -v

# Jalankan simulasi loop kendali PID di PC (mode simulasi tanpa hardware)
python -m firmware.main --simulate --steps 15
```

## Cara Menjalankan dengan Docker

```bash
docker build -t robot-microbit:dev -f docker/Dockerfile .
docker run --rm robot-microbit:dev
```

## Kontribusi & Versi

- Panduan kontribusi, penamaan branch, dan format *Conventional Commits*: [`CONTRIBUTING.md`](CONTRIBUTING.md)
- Riwayat perubahan versi: [`CHANGELOG.md`](CHANGELOG.md)
- Manifes rilis: [`release-manifest.yaml`](release-manifest.yaml)
