"""Program utama kendali low-level robot-microbit.

Menggabungkan:
- Driver perangkat keras Micro:bit Driver Module (firmware/microbit_driver.py)
- Pengendali PID pelacak garis 3-channel IR (firmware/pid_controller.py)
- Jalur keselamatan obstacle stop berbasis sensor ultrasonik (U14: P14/P15)
"""

import sys

from firmware import config
from firmware.microbit_driver import MicrobitDriverModule
from firmware.pid_controller import PIDController, compute_line_error


class MicrobitLineFollower:
    """Kontroler utama robot line follower micro:bit dengan proteksi halangan."""

    def __init__(self, driver=None, pid=None, base_speed=None, obstacle_stop_cm=None):
        self.driver = driver if driver is not None else MicrobitDriverModule()
        self.pid = pid if pid is not None else PIDController()
        self.base_speed = config.BASE_SPEED if base_speed is None else float(base_speed)
        self.obstacle_stop_cm = (
            config.OBSTACLE_STOP_CM
            if obstacle_stop_cm is None
            else float(obstacle_stop_cm)
        )
        self.last_error = 0.0

    def step(self, dt=config.CONTROL_DT_SEC):
        """Menjalankan satu siklus kendali: cek halangan -> baca IR -> PID -> motor.

        Returns:
            dict: Ringkasan telemetri siklus kendali untuk logging/pengujian.
        """
        distance_cm = self.driver.read_ultrasonic_cm()
        if distance_cm < self.obstacle_stop_cm:
            self.driver.emergency_stop()
            self.pid.reset()
            return {
                "state": "OBSTACLE_STOP",
                "distance_cm": distance_cm,
                "error": 0.0,
                "correction": 0.0,
                "motors": (0.0, 0.0),
                "buzzer": self.driver.buzzer_on,
                "rgb": self.driver.rgb_state,
            }

        ir_readings = self.driver.read_line_ir()
        error = compute_line_error(ir_readings, last_error=self.last_error)
        self.last_error = error

        correction = self.pid.compute(error, dt=dt)
        left_cmd = self.base_speed + correction
        right_cmd = self.base_speed - correction

        self.driver.set_buzzer(False)
        self.driver.set_rgb(0, 1, 0)  # LED Hijau (P13): operasi normal
        motors = self.driver.set_motors(left_cmd, right_cmd)

        return {
            "state": "TRACKING",
            "distance_cm": distance_cm,
            "ir": ir_readings,
            "error": error,
            "correction": correction,
            "motors": motors,
            "buzzer": self.driver.buzzer_on,
            "rgb": self.driver.rgb_state,
        }


def run_simulation(steps=10):
    """Menjalankan simulasi singkat di PC untuk demonstrasi respon PID & safety."""
    driver = MicrobitDriverModule(simulate=True)
    robot = MicrobitLineFollower(driver=driver)

    scenario = [
        ((0, 1, 0), 80.0),
        ((1, 0, 0), 75.0),
        ((1, 1, 0), 70.0),
        ((0, 1, 0), 65.0),
        ((0, 0, 1), 50.0),
        ((0, 1, 1), 40.0),
        ((0, 1, 0), 10.0),  # Halangan < 15 cm -> OBSTACLE_STOP
        ((0, 1, 0), 30.0),
    ]

    for idx in range(steps):
        ir_val, dist = scenario[idx % len(scenario)]
        driver.set_simulated_sensors(ir_readings=ir_val, distance_cm=dist)
        telemetry = robot.step()
        print(
            "[step=%02d] state=%-13s dist=%5.1fcm err=%+5.2f corr=%+6.2f motors=%s rgb=%s buz=%s"
            % (
                idx + 1,
                telemetry["state"],
                telemetry["distance_cm"],
                telemetry["error"],
                telemetry["correction"],
                tuple(round(m, 1) for m in telemetry["motors"]),
                telemetry["rgb"],
                telemetry["buzzer"],
            )
        )


if __name__ == "__main__":
    if "--simulate" in sys.argv:
        num_steps = 10
        if "--steps" in sys.argv:
            pos = sys.argv.index("--steps")
            if pos + 1 < len(sys.argv):
                num_steps = int(sys.argv[pos + 1])
        run_simulation(steps=num_steps)
    else:
        run_simulation(steps=8)
