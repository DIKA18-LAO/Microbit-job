"""Pengendali PID sederhana untuk pelacakan garis pada robot-microbit.

Dirancang portabel (Python murni) sehingga dapat berjalan pada MicroPython
BBC micro:bit maupun lingkungan pengujian Python 3 (unit test / CI).
"""

from firmware import config
from firmware.microbit_driver import clamp


def compute_line_error(ir_readings, last_error=0.0):
    """Mengonversi pembacaan 3 sensor garis IR (P0, P1, P2) menjadi error posisi.

    Konvensi:
        - Sensor kiri (P0) aktif   -> error = -1.0 (garis di kiri, belok kiri)
        - Sensor tengah (P1) aktif -> error =  0.0 (garis tepat di tengah)
        - Sensor kanan (P2) aktif  -> error = +1.0 (garis di kanan, belok kanan)
        - Dua sensor aktif         -> rata-rata bobot (mis. kiri+tengah = -0.5)
        - Tidak ada garis          -> pertahankan arah error terakhir (last_error)

    Args:
        ir_readings: Tuple/list 3 nilai biner (left, center, right).
        last_error: Nilai error sebelumnya untuk memori arah jika garis hilang.

    Returns:
        float: Error posisi garis pada rentang [-1.0, +1.0].
    """
    if len(ir_readings) != 3:
        raise ValueError("Pembacaan sensor IR harus berisi tepat 3 kanal (P0, P1, P2).")

    active_weight = 0.0
    active_count = 0
    for reading, weight in zip(ir_readings, config.LINE_IR_WEIGHTS):
        if reading:
            active_weight += weight
            active_count += 1

    if active_count == 0:
        return float(last_error)
    return active_weight / active_count


class PIDController:
    """Pengendali Proportional-Integral-Derivative (PID) diskrit dengan anti-windup."""

    def __init__(
        self,
        kp=config.PID_KP,
        ki=config.PID_KI,
        kd=config.PID_KD,
        output_min=config.PID_OUTPUT_MIN,
        output_max=config.PID_OUTPUT_MAX,
        anti_windup=config.PID_ANTI_WINDUP,
        integral_limit=config.PID_INTEGRAL_LIMIT,
    ):
        if output_min >= output_max:
            raise ValueError("output_min harus lebih kecil daripada output_max.")
        if integral_limit is not None and integral_limit <= 0.0:
            raise ValueError("integral_limit harus bernilai positif atau None.")

        self.kp = float(kp)
        self.ki = float(ki)
        self.kd = float(kd)
        self.output_min = float(output_min)
        self.output_max = float(output_max)
        self.anti_windup = bool(anti_windup)
        self.integral_limit = None if integral_limit is None else float(integral_limit)

        self.integral = 0.0
        self.prev_error = 0.0
        self._initialized = False

    def reset(self):
        """Mengatur ulang state internal integrator dan derivatif."""
        self.integral = 0.0
        self.prev_error = 0.0
        self._initialized = False

    def compute(self, error, dt=config.CONTROL_DT_SEC):
        """Menghitung keluaran kendali PID untuk satu langkah waktu diskrit.

        Mekanisme anti-windup (bila aktif):
            1. Conditional integration: menghentikan akumulasi integral saat
               keluaran sudah tersaturasi dan error mendorong semakin jauh ke
               arah saturasi yang sama.
            2. Integral clamping: membatasi nilai akumulator integral pada
               [-integral_limit, +integral_limit].

        Args:
            error: Selisih setpoint terhadap posisi terukur.
            dt: Periode sampling dalam detik (> 0).

        Returns:
            float: Keluaran koreksi kemudi tersaturasi pada [output_min, output_max].
        """
        if dt <= 0.0:
            raise ValueError("Periode sampling dt harus bernilai positif.")

        error = float(error)
        proportional = self.kp * error

        if self._initialized:
            derivative = (error - self.prev_error) / dt
        else:
            derivative = 0.0
            self._initialized = True
        derivative_term = self.kd * derivative

        candidate_integral = self.integral + error * dt
        if self.anti_windup and self.integral_limit is not None:
            candidate_integral = clamp(
                candidate_integral, -self.integral_limit, self.integral_limit
            )

        candidate_output = proportional + (self.ki * candidate_integral) + derivative_term
        saturated_high = candidate_output > self.output_max
        saturated_low = candidate_output < self.output_min

        if self.anti_windup and (
            (saturated_high and error > 0.0) or (saturated_low and error < 0.0)
        ):
            # Conditional integration: tahan nilai integral agar tidak terjadi windup
            integral_term = self.ki * self.integral
        else:
            self.integral = candidate_integral
            integral_term = self.ki * self.integral

        self.prev_error = error
        raw_output = proportional + integral_term + derivative_term
        return clamp(raw_output, self.output_min, self.output_max)
