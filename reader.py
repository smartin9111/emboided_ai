import time
from ev3dev2.sensor import INPUT_1, INPUT_2, INPUT_3, INPUT_4
from ev3dev2.sensor.lego import ColorSensor, LightSensor
from ev3dev2.sensor.lego import UltrasonicSensor
from ev3dev2.button import Button
from ev3dev2.sound import Sound


class Reader:
    def __init__(self):
        btn = Button()
        spkr = Sound()
        print("CALIBRATION STARTED")
        spkr.beep()
        self.l_s = ColorSensor(INPUT_1)
        self.c_s = LightSensor(INPUT_2)
        self.r_s = ColorSensor(INPUT_3)
        self.us = UltrasonicSensor()
        print("place sensors on black")
        while not btn.enter:
            time.sleep(0.1)
        l = []
        c = []
        r = []
        for i in range(20):
            l.append(self.l_s.reflected_light_intensity)
            c.append(self.c_s.reflected_light_intensity)
            r.append(self.r_s.reflected_light_intensity)
            time.sleep(0.01)
        self.l_b = sum(l)/len(l)
        self.c_b = sum(c)/len(c)
        self.r_b = sum(r)/len(r)
        spkr.beep()
        print("place sensors on white")
        while not btn.enter:
            time.sleep(0.1)
        l = []
        c = []
        r = []
        for i in range(20):
            l.append(self.l_s.reflected_light_intensity)
            c.append(self.c_s.reflected_light_intensity)
            r.append(self.r_s.reflected_light_intensity)
            time.sleep(0.01)
        self.l_w = sum(l)/len(l)
        self.c_w = sum(c)/len(c)
        self.r_w = sum(r)/len(r)
        self.t_l = (self.l_b + self.l_w)/2
        self.t_c = (self.c_b + self.c_w)/2
        self.t_r = (self.r_b + self.r_w)/2
        print("CALIBRATION DONE")

    def _normalize(self, val, black, white):
        val = max(black, min(white, val))
        return (val - black) / (white - black) * 2.0 - 1.0

    def get_thresholds(self):
        return [self.t_l, self.t_c, self.t_r]

    def read_lights(self):
        l_n = self._normalize(
            self.l_s.reflected_light_intensity, self.l_b, self.l_w)
        c_n = self._normalize(
            self.c_s.reflected_light_intensity, self.c_b, self.c_w)
        r_n = self._normalize(
            self.r_s.reflected_light_intensity, self.r_b, self.r_w)
        return [l_n, c_n, r_n]

    def read_us(self):
        return self.us.value()


if __name__ == "__main__":
    reader = Reader()
    while True:
        print(reader.read_lights())
        time.sleep(0.1)
