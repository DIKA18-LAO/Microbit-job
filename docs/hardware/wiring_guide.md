# Panduan Pengkabelan (*Wiring Guide*) `robot-microbit`

Acuan visual: [`../../hardware/schematics/microbit_driver_schematic.jpg`](../../hardware/schematics/microbit_driver_schematic.jpg)

## Diagram Alir Koneksi

```mermaid
flowchart LR
    BAT["U3 Battery"] --> TP["U2 TP4056"]
    TP -- "OUT+" --> SW["DIP1 Switch"]
    SW -- "VINDRV" --> VCC["U10 VCC DRV"]
    VCC --> DRV["Micro:bit Driver Module"]
    TP -- "OUT- / GND" --> GND["Common GND"]
    DRV --> HDR["U16 14-Pin HDR"]
    HDR -- "P0, P1, P2, 3.3V" --> IR["U6 Line IR 3-ch"]
    HDR -- "P8" --> BUZ["BUZZER1"]
    HDR -- "P14, P15, 5V" --> US["U14 Ultrasonik"]
    HDR -- "P12, P13, P16 (via 220 Ohm)" --> RGB["LED RGB 5mm"]
    DRV -- "M1 / M2 PWM" --> MOT["Motor DC Kiri & Kanan"]
```

## Prosedur Pemeriksaan Sebelum Power-On

1. Pastikan polaritas baterai pada **`U3`** sesuai (`B+` ke positif, `B-` ke negatif) pada **`U2` TP4056**.
2. Pastikan **`DIP1`** dalam posisi **OFF** sebelum memasang BBC micro:bit ke **Micro:bit Driver Module**.
3. Verifikasi kontinuitas **`GND`** bersama antara `U16` (Pin 12), `U6` (Pin 5), `BUZZER1` (Pin 2), `U14` (Pin 4), katoda LED RGB, dan `U10` (Pin 1).
4. Verifikasi tidak ada hubung singkat antara jalur **`3.3V`** (Pin 13), **`5V`** (Pin 14), dan **`GND`** (Pin 12).
5. Perhatikan bahwa pin 10 dan 11 pada `U16` adalah **No Connect (NC)** dan tidak boleh dihubungkan ke catu daya.
6. Nyalakan saklar `DIP1` ke posisi **ON**; LED RGB biru (`P16`) menandakan sistem masuk tahap inisialisasi (*standby*).
