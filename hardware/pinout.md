# Pemetaan Pin & Hardware (`robot-microbit`)

Acuan skematik: [`schematics/microbit_driver_schematic.jpg`](schematics/microbit_driver_schematic.jpg)
(EasyEDA `Sheet_1`, Revisi `1.0`, Tanggal `2026-10-24`, Drawn By: `yuyunrhmwti17`).

## 1. Header Utama: `U16` — `MICROBIT DRIVER HDR` (14-Pin)

| Pin Header | Label Sinyal | Arah | Koneksi Perangkat | Keterangan |
| :---: | :---: | :---: | :--- | :--- |
| 1 | `P0` | Input | `U6` LINE IR (Pin 1) | Sensor garis IR Kiri |
| 2 | `P1` | Input | `U6` LINE IR (Pin 2) | Sensor garis IR Tengah |
| 3 | `P2` | Input | `U6` LINE IR (Pin 3) | Sensor garis IR Kanan |
| 4 | `P8` | Output | `BUZZER1` (Pin 1 / `+`) | Buzzer indikator & alarm keselamatan |
| 5 | `P12` | Output | LED RGB 5mm (Red via `R1` 220Ω) | Status Error / Obstacle Stop |
| 6 | `P13` | Output | LED RGB 5mm (Green via `R2` 220Ω) | Status Normal / Line Following |
| 7 | `P14` | Output | `U14` ULTRASONIK (Pin 2) | Sinyal Trigger sensor ultrasonik |
| 8 | `P15` | Input | `U14` ULTRASONIK (Pin 3) | Sinyal Echo sensor ultrasonik |
| 9 | `P16` | Output | LED RGB 5mm (Blue via `R3` 220Ω) | Status Standby / Kalibrasi |
| 10 | `NC` | - | *No Connect Flag* | Tidak digunakan |
| 11 | `NC` | - | *No Connect Flag* | Tidak digunakan |
| 12 | `GND` | Power | Common Ground | Referensi 0V seluruh modul |
| 13 | `3.3V` | Power | `U6` LINE IR (Pin 4) | Catu daya 3.3V sensor garis |
| 14 | `5V` | Power | `U14` ULTRASONIK (Pin 1) | Catu daya 5V sensor ultrasonik |

## 2. Subsistem Daya (`Power & Charging`)

| Desainator | Komponen | Koneksi Pin | Keterangan |
| :---: | :--- | :--- | :--- |
| `U2` | **TP4056** | `B+`/`B-` ke `U3`; `OUT-` ke `GND`; `OUT+` ke `DIP1` | Modul charger baterai Li-Ion dengan proteksi |
| `U3` | **BATTERY** | Pin 1 = `B-`, Pin 2 = `B+` | Konektor baterai Li-Ion 1S (3.7V) |
| `DIP1` | **Switch** | Seri antara `OUT+` dan `VINDRV` | Saklar daya utama (*Main Power Switch*) |
| `U10` | **VCC DRV** | Pin 1 = `GND`, Pin 2 = `VINDRV` | Jalur catu daya menuju Micro:bit Driver Module |

## 3. Subsistem Sensor & Indikator

### a. `U6` — Sensor Garis IR 3-Channel (`LINE IR`)
- Pin 1: `P0` (Kiri)
- Pin 2: `P1` (Tengah)
- Pin 3: `P2` (Kanan)
- Pin 4: `3.3V`
- Pin 5: `GND`

### b. `U14` — Sensor Jarak Ultrasonik (`ULTRASONIK`)
- Pin 1: `5V`
- Pin 2: `P14` (`TRIG`)
- Pin 3: `P15` (`ECHO`)
- Pin 4: `GND`

### c. `BUZZER1` — Buzzer Aktif/Pasif
- Pin 1 (`+`): `P8`
- Pin 2 (`-`): `GND`

### d. `LED RGB 5mm` (Common Cathode)
- Anoda Red (`R`): `P12` melalui resistor `220Ω` (`R1`)
- Anoda Green (`G`): `P13` melalui resistor `220Ω` (`R2`)
- Anoda Blue (`B`): `P16` melalui resistor `220Ω` (`R3`)
- Katoda Bersama: `GND`

## 4. Aktuator Motor (Micro:bit Driver Module)
Motor DC kiri dan kanan dikendalikan melalui kanal motor bawaan pada **Micro:bit Driver Module** (catu daya motor dari jalur `VINDRV` / `U10 VCC DRV`, komunikasi kontrol melalui antarmuka driver module Micro:bit I2C/PWM).
