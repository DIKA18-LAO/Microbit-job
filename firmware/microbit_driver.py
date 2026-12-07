"""Driver perangkat keras untuk Micro:bit Driver Module (robot-microbit).

Menyediakan antarmuka terpadu untuk:
- Sensor garis IR 3-channel (U6: P0, P1, P2)
- Sensor jarak ultrasonik (U14: P14 Trig, P15 Echo)
- Buzzer keselamatan (BUZZER1: P8)
- Indikator LED RGB 5mm (P12 Merah, P13 Hijau, P16 Biru)
- Kendali motor DC kiri/kanan pada Micro:bit Driver Module (catu VINDRV / U10)

Mendukung eksekusi langsung di BBC micro:bit (MicroPython) maupun mode
simulasi di PC untuk pengujian unit dan CI/CD.
"""

from firmware import config

try:
    import microbit  # type: ignore
    import machine  # type: ignore

    HAS_MICROBIT_HW = True
except ImportError:
    microbit = None
    machine = None
    HAS_MICROBIT_HW = False


def clamp(value, min_val, max_val):
    """Membatasi nilai agar selalu berada pada rentang [min_val, max_val]."""
    if value < min_val:
        return min_val
    if value > max_val:
        return max_val
    return value


class MicrobitDriverModule:
    """Abstraksi Micro:bit Driver Module sesuai skematik EasyEDA Sheet_1 Rev 1.0."""

    def __init__(self, simulate=None, max_speed=None):
        self.simulate = (not HAS_MICROBIT_HW) if simulate is None else bool(simulate)
        self.max_speed = config.MAX_SPEED if max_speed is None else float(max_speed)

        # State internal untuk telemetri & verifikasi unit test
        self.left_speed = 0.0
        self.right_speed = 0.0
        self.buzzer_on = False
        self.rgb_state = (0, 0, 0)  # (R, G, B) bernilai 0 atau 1
        self._sim_ir = (0, 1, 0)    # (P0 kiri, P1 tengah, P2 kanan)
        self._sim_distance_cm = 100.0

        if not self.simulate:
            self._init_hardware()

    def _init_hardware(self):
        """Inisialisasi pin GPIO dan bus I2C pada BBC micro:bit fisik."""
        self._pins = {
            "P0": microbit.pin0,
            "P1": microbit.pin1,
            "P2": microbit.pin2,
            "P8": microbit.pin8,
            "P12": microbit.pin12,
            "P13": microbit.pin13,
            "P14": microbit.pin14,
            "P15": microbit.pin15,
            "P16": microbit.pin16,
        }
        # Matikan aktuator & nyalakan LED Biru (standby) saat start-up
        self.set_buzzer(False)
        self.set_rgb(0, 0, 1)
        self.stop_motors()

    def set_simulated_sensors(self, ir_readings=None, distance_cm=None):
        """Mengatur nilai sensor virtual untuk pengujian/simulasi di PC."""
        if ir_readings is not None:
            if len(ir_readings) != 3:
                raise ValueError("Sensor Line IR (U6) harus memiliki tepat 3 kanal (P0, P1, P2).")
            self._sim_ir = tuple(1 if v else 0 for v in ir_readings)
        if distance_cm is not None:
            self._sim_distance_cm = float(distance_cm)

    def read_line_ir(self):
        """Membaca 3 sensor garis IR (P0 kiri, P1 tengah, P2 kanan).

        Returns:
            tuple[int, int, int]: Nilai biner (left, center, right), 1 = garis terdeteksi.
        """
        if self.simulate:
            return self._sim_ir
        left = self._pins[config.PIN_LINE_LEFT].read_digital()
        center = self._pins[config.PIN_LINE_CENTER].read_digital()
        right = self._pins[config.PIN_LINE_RIGHT].read_digital()
        return (left, center, right)

    def read_ultrasonic_cm(self):
        """Membaca jarak halangan dari sensor U14 (P14 Trig, P15 Echo) dalam cm."""
        if self.simulate:
            return self._sim_distance_cm

        trig = self._pins[config.PIN_ULTRASONIC_TRIG]
        echo = self._pins[config.PIN_ULTRASONIC_ECHO]
        trig.write_digital(0)
        microbit.sleep(2)
        trig.write_digital(1)
        # Pulsa trigger 10 us pada MicroPython micro:bit
        trig.write_digital(0)
        pulse_us = machine.time_pulse_us(echo, 1, 30000)
        if pulse_us < 0:
            return 400.0
        return (pulse_us * 0.0343) / 2.0

    def set_buzzer(self, active):
        """Mengaktifkan atau mematikan BUZZER1 pada pin P8."""
        self.buzzer_on = bool(active)
        if not self.simulate:
            self._pins[config.PIN_BUZZER].write_digital(1 if self.buzzer_on else 0)

    def set_rgb(self, red, green, blue):
        """Mengatur LED RGB 5mm Common Cathode pada pin P12 (R), P13 (G), P16 (B)."""
        r = 1 if red else 0
        g = 1 if green else 0
        b = 1 if blue else 0
        self.rgb_state = (r, g, b)
        if not self.simulate:
            self._pins[config.PIN_LED_RED].write_digital(r)
            self._pins[config.PIN_LED_GREEN].write_digital(g)
            self._pins[config.PIN_LED_BLUE].write_digital(b)

    def set_motors(self, left_speed, right_speed):
        """Mengatur kecepatan motor DC kiri dan kanan (persentase PWM tersaturasi)."""
        self.left_speed = clamp(float(left_speed), -self.max_speed, self.max_speed)
        self.right_speed = clamp(float(right_speed), -self.max_speed, self.max_speed)

        if not self.simulate:
            self._write_driver_i2c_motor(0, self.left_speed)
            self._write_driver_i2c_motor(1, self.right_speed)

        return (self.left_speed, self.right_speed)

    def _write_driver_i2c_motor(self, channel, speed_percent):
        """Mengirim perintah PWM motor ke Micro:bit Driver Module melalui I2C."""
        duty = int(abs(speed_percent) / 100.0 * 255)
        direction = 1 if speed_percent >= 0 else 0
        payload = bytes([channel & 0xFF, direction, duty & 0xFF])
        microbit.i2c.write(config.DRIVER_I2C_ADDR, payload)

    def stop_motors(self):
        """Menghentikan kedua motor secara aman."""
        return self.set_motors(0.0, 0.0)

    def emergency_stop(self):
        """Prosedur berhenti darurat: matikan motor, nyalakan LED Merah (P12) & Buzzer (P8)."""
        self.stop_motors()
        self.set_rgb(1, 0, 0)
        self.set_buzzer(True)
