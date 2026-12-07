"""Unit test untuk pengendali PID, sensor Line IR 3-ch, dan safety obstacle stop."""

import unittest

from firmware.main import MicrobitLineFollower
from firmware.microbit_driver import MicrobitDriverModule
from firmware.pid_controller import PIDController, compute_line_error


class TestLineErrorComputation(unittest.TestCase):
    """Menguji konversi pembacaan sensor U6 LINE IR (P0, P1, P2) ke nilai error."""

    def test_center_sensor_produces_zero_error(self):
        self.assertEqual(compute_line_error((0, 1, 0)), 0.0)

    def test_left_and_right_sensors_produce_symmetric_errors(self):
        self.assertEqual(compute_line_error((1, 0, 0)), -1.0)
        self.assertEqual(compute_line_error((0, 0, 1)), 1.0)
        self.assertEqual(compute_line_error((1, 1, 0)), -0.5)
        self.assertEqual(compute_line_error((0, 1, 1)), 0.5)

    def test_line_lost_retains_last_error_direction(self):
        self.assertEqual(compute_line_error((0, 0, 0), last_error=-1.0), -1.0)
        self.assertEqual(compute_line_error((0, 0, 0), last_error=0.5), 0.5)


class TestPIDController(unittest.TestCase):
    """Menguji respon dasar PID dan saturasi keluaran PWM."""

    def test_proportional_only_response(self):
        pid = PIDController(kp=10.0, ki=0.0, kd=0.0, output_min=-80.0, output_max=80.0)
        self.assertAlmostEqual(pid.compute(error=1.0, dt=0.1), 10.0)
        self.assertAlmostEqual(pid.compute(error=-0.5, dt=0.1), -5.0)
        self.assertAlmostEqual(pid.compute(error=0.0, dt=0.1), 0.0)

    def test_output_saturation_clamps_to_safe_limits(self):
        pid = PIDController(kp=200.0, ki=0.0, kd=0.0, output_min=-80.0, output_max=80.0)
        self.assertEqual(pid.compute(error=1.0, dt=0.02), 80.0)
        self.assertEqual(pid.compute(error=-1.0, dt=0.02), -80.0)

    def test_derivative_and_integral_terms(self):
        pid = PIDController(kp=2.0, ki=5.0, kd=1.0, output_min=-80.0, output_max=80.0)
        # Langkah 1: P = 2*1 = 2, I = 5*(1*0.1) = 0.5, D = 0 (inisialisasi) -> 2.5
        out1 = pid.compute(error=1.0, dt=0.1)
        self.assertAlmostEqual(out1, 2.5)
        # Langkah 2: error naik ke 2.0 -> P=4, I=5*(0.1+0.2)=1.5, D=1*(1.0/0.1)=10 -> 15.5
        out2 = pid.compute(error=2.0, dt=0.1)
        self.assertAlmostEqual(out2, 15.5)

    def test_invalid_dt_raises_value_error(self):
        pid = PIDController()
        with self.assertRaises(ValueError):
            pid.compute(error=1.0, dt=0.0)


class TestPIDAntiWindup(unittest.TestCase):
    """Menguji efektivitas anti-windup (clamping & conditional integration)."""

    def test_anti_windup_prevents_integral_growth_during_saturation(self):
        pid_aw = PIDController(
            kp=50.0,
            ki=10.0,
            kd=0.0,
            output_min=-80.0,
            output_max=80.0,
            anti_windup=True,
            integral_limit=20.0,
        )
        pid_no_aw = PIDController(
            kp=50.0,
            ki=10.0,
            kd=0.0,
            output_min=-80.0,
            output_max=80.0,
            anti_windup=False,
            integral_limit=None,
        )

        # Beri error besar berulang sehingga keluaran jenuh di +80.0
        for _ in range(50):
            out_aw = pid_aw.compute(error=2.0, dt=0.1)
            out_no_aw = pid_no_aw.compute(error=2.0, dt=0.1)
            self.assertEqual(out_aw, 80.0)
            self.assertEqual(out_no_aw, 80.0)

        # Integrator tanpa anti-windup membengkak, sedangkan dengan anti-windup tertahan
        self.assertGreater(pid_no_aw.integral, 9.0)
        self.assertLessEqual(abs(pid_aw.integral), 20.0)
        self.assertLess(pid_aw.integral, pid_no_aw.integral)

    def test_anti_windup_recovers_faster_on_error_reversal(self):
        pid_aw = PIDController(
            kp=10.0,
            ki=20.0,
            kd=0.0,
            output_min=-80.0,
            output_max=80.0,
            anti_windup=True,
            integral_limit=10.0,
        )
        pid_no_aw = PIDController(
            kp=10.0,
            ki=20.0,
            kd=0.0,
            output_min=-80.0,
            output_max=80.0,
            anti_windup=False,
            integral_limit=None,
        )

        for _ in range(30):
            pid_aw.compute(error=5.0, dt=0.1)
            pid_no_aw.compute(error=5.0, dt=0.1)

        # Saat error berbalik negatif, PID dengan anti-windup segera menurunkan output
        rev_aw = pid_aw.compute(error=-1.0, dt=0.1)
        rev_no_aw = pid_no_aw.compute(error=-1.0, dt=0.1)
        self.assertLess(rev_aw, rev_no_aw)

    def test_integral_clamping_respects_integral_limit(self):
        pid = PIDController(
            kp=1.0,
            ki=1.0,
            kd=0.0,
            output_min=-80.0,
            output_max=80.0,
            anti_windup=True,
            integral_limit=5.0,
        )
        for _ in range(100):
            pid.compute(error=1.0, dt=0.1)
        self.assertLessEqual(pid.integral, 5.0)
        self.assertGreaterEqual(pid.integral, -5.0)


class TestMicrobitLineFollowerSafety(unittest.TestCase):
    """Menguji integrasi driver micro:bit, tracking garis, dan obstacle stop."""

    def test_normal_line_tracking_activates_green_led_and_motors(self):
        driver = MicrobitDriverModule(simulate=True, max_speed=80.0)
        driver.set_simulated_sensors(ir_readings=(0, 1, 0), distance_cm=50.0)
        robot = MicrobitLineFollower(driver=driver, base_speed=50.0, obstacle_stop_cm=15.0)

        telemetry = robot.step(dt=0.02)
        self.assertEqual(telemetry["state"], "TRACKING")
        self.assertEqual(telemetry["motors"], (50.0, 50.0))
        self.assertEqual(telemetry["rgb"], (0, 1, 0))
        self.assertFalse(telemetry["buzzer"])

    def test_obstacle_stop_triggers_emergency_stop_red_led_and_buzzer(self):
        driver = MicrobitDriverModule(simulate=True, max_speed=80.0)
        driver.set_simulated_sensors(ir_readings=(0, 1, 0), distance_cm=10.0)
        robot = MicrobitLineFollower(driver=driver, base_speed=50.0, obstacle_stop_cm=15.0)

        telemetry = robot.step(dt=0.02)
        self.assertEqual(telemetry["state"], "OBSTACLE_STOP")
        self.assertEqual(telemetry["motors"], (0.0, 0.0))
        self.assertEqual(telemetry["rgb"], (1, 0, 0))
        self.assertTrue(telemetry["buzzer"])


if __name__ == "__main__":
    unittest.main()
