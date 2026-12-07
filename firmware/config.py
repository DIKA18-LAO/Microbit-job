"""Konfigurasi pinout dan parameter kendali low-level untuk robot-microbit.

Pemetaan pin mengacu langsung pada skematik EasyEDA Sheet_1 Rev 1.0
(Header U16 MICROBIT DRIVER HDR 14-pin).
"""

# Pemetaan Pin Header U16 (MICROBIT DRIVER HDR)
PIN_LINE_LEFT = "P0"       # U16 Pin 1 -> U6 LINE IR Pin 1 (Kiri)
PIN_LINE_CENTER = "P1"     # U16 Pin 2 -> U6 LINE IR Pin 2 (Tengah)
PIN_LINE_RIGHT = "P2"      # U16 Pin 3 -> U6 LINE IR Pin 3 (Kanan)
PIN_BUZZER = "P8"          # U16 Pin 4 -> BUZZER1 Pin 1 (+)
PIN_LED_RED = "P12"        # U16 Pin 5 -> LED RGB 5mm (R via R1 220 Ohm)
PIN_LED_GREEN = "P13"      # U16 Pin 6 -> LED RGB 5mm (G via R2 220 Ohm)
PIN_ULTRASONIC_TRIG = "P14"  # U16 Pin 7 -> U14 ULTRASONIK Pin 2 (TRIG)
PIN_ULTRASONIC_ECHO = "P15"  # U16 Pin 8 -> U14 ULTRASONIK Pin 3 (ECHO)
PIN_LED_BLUE = "P16"       # U16 Pin 9 -> LED RGB 5mm (B via R3 220 Ohm)

# Alamat I2C default Micro:bit Driver Module (PCA9685 / Motor Driver Shield)
DRIVER_I2C_ADDR = 0x40

# Parameter PID hasil kalibrasi uji lintasan
PID_KP = 18.0
PID_KI = 0.5
PID_KD = 6.0
PID_ANTI_WINDUP = True
PID_INTEGRAL_LIMIT = 40.0  # Batas maksimum akumulator integral (anti-windup)
CONTROL_DT_SEC = 0.02      # 50 Hz loop kendali

# Batas keluaran & kecepatan motor (batas aman PWM -80% s.d. +80%)
BASE_SPEED = 50.0
MAX_SPEED = 80.0
MIN_SPEED = -80.0
PID_OUTPUT_MIN = -80.0
PID_OUTPUT_MAX = 80.0

# Parameter keselamatan
OBSTACLE_STOP_CM = 15.0    # Hentikan robot jika halangan < 15 cm
LINE_IR_WEIGHTS = (-1.0, 0.0, 1.0)
