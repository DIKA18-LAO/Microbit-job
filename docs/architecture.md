# Arsitektur Sistem `robot-microbit`

Desain `robot-microbit` mengikuti pemisahan 4 lapisan sistem robot (Gambar 1.2 pada Modul Version Control & CI/CD untuk Robotika).

## Diagram Lapisan Sistem

```mermaid
flowchart TD
    HLC["High Level Control<br/>robot_perception + CI/CD Quality Gate"] --> MLC["Mid Level Control<br/>URDF + pid_params.yaml + nav_params.yaml"]
    MLC --> LLC["Low Level Control (firmware/)<br/>PID Controller + Micro:bit Driver + Safety Stop"]
    LLC --> HW["Hardware (hardware/)<br/>BBC micro:bit + Driver Module (U16) + TP4056 + IR + Ultrasonik + Buzzer + LED RGB"]
```

## Aliran Kendali Utama (Low Level Loop)

1. **Pembacaan Sensor Keselamatan (`U14` Ultrasonik — `P14`/`P15`)**:
   - Jika jarak halangan `< OBSTACLE_STOP_CM` (15 cm), motor segera dihentikan (`0, 0`), **LED Merah (`P12`)** menyala, dan **Buzzer (`P8`)** aktif.
2. **Pembacaan Sensor Garis (`U6` LINE IR — `P0`, `P1`, `P2`)**:
   - Pembacaan 3 sensor dikonversi menjadi error posisi garis berbobot pada rentang `[-1.0, +1.0]` (`-1.0` = garis di kiri `P0`, `0.0` = garis di tengah `P1`, `+1.0` = garis di kanan `P2`).
3. **Perhitungan PID (`firmware/pid_controller.py`)**:
   - Menghitung koreksi kemudi `u(t) = Kp*e + Ki*integral(e) + Kd*de/dt` dengan saturasi keluaran untuk melindungi aktuator.
   - Mekanisme *anti-windup* mencegah akumulasi integral berlebih saat keluaran tersaturasi.
4. **Penggerak Motor (`firmware/microbit_driver.py`)**:
   - Kecepatan motor kiri = `clamp(BASE_SPEED + correction, -MAX_SPEED, MAX_SPEED)`
   - Kecepatan motor kanan = `clamp(BASE_SPEED - correction, -MAX_SPEED, MAX_SPEED)`
   - **LED Hijau (`P13`)** menyala saat operasi pelacakan garis normal.
