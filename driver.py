import time
import sys
from ev3dev2.button import Button
from ev3dev2.motor import LargeMotor, OUTPUT_A, OUTPUT_B


class Driver:
    def __init__(self, thresholds):
        self.l_t = thresholds[0]
        self.c_t = thresholds[1]
        self.r_t = thresholds[2]
        self.left_motor = LargeMotor(OUTPUT_A)
        self.left_motor.polarity = 'inversed'
        self.right_motor = LargeMotor(OUTPUT_B)
        self.right_motor.polarity = 'inversed'
        self.base_speed = 30
        self.hard_err = 0.8
        self.hard_i = 1.2
        self.hard_spd = 40
        self.kp = 0.6
        self.kd = 0.6
        self.ki = 0.1
        self.ll = 4
        self.llc = 0.8
        self.lli = 3
        self.cc = 1
        self.prev_c = 0
        self.last_error = 0
        self.last_correction = 0
        self.integral = 0
        self.initial = None
        self.left_lost = False
        self.right_lost = False
        self.just_switched = False

    def set_params(self):
        self.stop()
        if input("Press 1 to adjust base_speed: ") == "1":
            self.base_speed = int(input("Set new speed: "))
        if input("Press 1 if you want to set up PID: ") == "1":
            self.kp = float(input("Set new P param: "))
            self.kd = float(input("Set new D param: "))
            self.ki = float(input("Set new I param: "))
        if input("Press 1 if you want to set up line lost params: ") == "1":
            self.ll = float(input("Set new Line lost coeff: "))
            self.llc = float(input("Set new line lost threshold: "))
            self.lli = float(input("Set new integral coeff: "))
        if input("Press 1 if you want to set up new corner params: ") == "1":
            self.cc = float(input("Set new corner coeff: "))

    def drive(self, lights):
        try:
            left_n, center_n, right_n = lights

    # --------------------------------------------------
    # 1. Steering error (side sensors only)
    # --------------------------------------------------
            error = right_n - left_n

    # --------------------------------------------------
    # 2. Integral term (with gating and anti-windup)
    # --------------------------------------------------
    # Integrate only when center sensor sees the line
            if center_n < -0.5 or left_n < -0.6 or right_n < -0.6:
                self.integral += error
                self.integral = max(-1.5, min(1.5, self.integral))
            else:
                # Prevent windup during corners / loss
                self.integral *= 0.5

    # --------------------------------------------------
    # 3. Derivative term
    # --------------------------------------------------
            derivative = error - self.last_error
            self.last_error = error

    # --------------------------------------------------
    # 4. PID correction
    # --------------------------------------------------
            correction = (
                (self.kp * error) +
                (self.ki * self.integral) +
                (self.kd * derivative)
            )

            self.last_correction = correction

    # --------------------------------------------------
    # Hard turns
    # --------------------------------------------------
            """
                        if abs(error) > self.hard_err and abs(self.integral) > self.hard_i:
                                if error > 0:
                                        self.left_motor.on(-self.hard_spd)
                                        self.right_motor.on(self.hard_spd * 0.6)
                                else:
                                        self.left_motor.on(self.hard_spd * 0.6)
                                        self.right_motor.on(-self.hard_spd)
                                return
                        """
    # --------------------------------------------------
    # 5. Line-lost / dotted-line handling
    # --------------------------------------------------
            if (left_n > self.llc and center_n > self.llc) or (center_n > self.llc and right_n > self.llc):
                correction = self.last_correction * self.ll
                self.integral *= self.lli

    # --------------------------------------------------
    # 6. Sharp corner handling (90° turns)
    # --------------------------------------------------
            if self.prev_c < -0.8 and center_n > -0.4:
                self.integral = 0.0
                self.prev_c = center_n
                c_speed = base_speed * self.cc
                if left_n < -0.5:
                    self.left_motor.on(-c_speed)
                    self.right_motor.on(c_speed)
                    return
                elif right_n < -0.5:
                    self.left_motor.on(c_speed)
                    self.right_motor.on(-c_speed)
                    return
            self.prev_c = center_n
    # --------------------------------------------------
    # 7. Speed scaling
    # --------------------------------------------------
            max_corr = 1.5
            correction = max(-max_corr, min(max_corr, correction))
            # speed_scale = max(0.25, 1.0 - abs(correction))
            # speed = self.base_speed * speed_scale
            speed = self.base_speed
            left_speed = speed - correction * self.base_speed
            right_speed = speed + correction * self.base_speed

            left_speed = max(-100, min(100, left_speed))
            right_speed = max(-100, min(100, right_speed))

            self.left_motor.on(left_speed)
            self.right_motor.on(right_speed)

        except Exception:
            self.left_motor.off()
            self.left_motor.off()

    def stop(self):
        self.left_motor.off()
        self.right_motor.off()

    def go(self):
        self.left_motor.on(5)
        self.right_motor.on(5)

    def turn(self, lights):
        l, c, r = lights
        if not self.just_switched:
            self.left_motor.on(10)
            self.right_motor.on(-10)
            time.sleep(6)
            self.just_switched = True
            return False
        if l > -0.8 and c > -0.8 and r > -0.8:
            self.left_motor.on(10)
            self.right_motor.on(-10)
            return False
        else:
            print(l)
            print(c)
            print(r)
            return True

    def search(self, us):
        if self.initial == None:
            self.initial = us

        if not self.left_lost:
            self.left_motor.on(-10)
            self.right_motor.on(10)
            if us > self.initial+10:
                self.left_lost = True
                self.just_switched = True
            return True
        if self.just_switched:
            self.left_motor.on(10)
            self.right_motor.on(-10)
            if us <= self.initial+10:
                self.just_switched = False
            return True
        if not self.right_lost:
            self.left_motor.on(10)
            self.right_motor.on(-10)
            if us > self.initial+10:
                self.right_lost = True
            return True

        self.left_motor.on(-10)
        self.right_motor.on(10)
        if us <= self.initial+10:
            print("FOUND")
            return False
        return True


if __name__ == "__main__":
    pass
