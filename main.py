import time
from reader import Reader
from driver import Driver
from ev3dev2.button import Button

reader = None
driver = None
button = Button()
last_time = None
searching = False
found = False
picked = False
to_start = False
to_search = False
start = None
done = False
tl = 60


def search_condition(lights, us):
    global driver
    global found
    global searching
    l_val, c_val, r_val = lights

    if l_val > -0.2 and c_val > -0.2 and r_val > -0.2 and us < 150 or searching and not found:
        if not driver.search(us):
            found = True
            searching = False
        else:
            searching = True


def found_condition(us):
    global driver
    global picked
    if us <= 40:
        print("got it")
        driver.stop()
        picked = True
    else:
        driver.go()


def drop_condition(lights):
    global driver
    global done
    left_n, center_n, right_n = lights
    if left_n > 0.2 and center_n > 0.2 and right_n > 0.2:
        driver.stop()
        done = True


def setup():
    global reader
    global driver
    global start
    reader = Reader()
    thresholds = reader.get_thresholds()
    driver = Driver(thresholds)
    start = time.time()


def loop():
    global reader
    global driver
    global button
    global searching
    global found
    global picked
    global to_start
    global to_search
    global start
    global tl
    try:
        while True:
            lights = reader.read_lights()
            us = reader.read_us()
            if done:
                break
            if to_search and not found and not to_start:
                search_condition(lights, us)
                if searching:
                    continue
            if found and not picked:
                found_condition(us)
                continue
            if picked:
                if driver.turn(lights):
                    to_start = True
                    picked = False
                    found = False
                    print("RETURNING TO START")
                    start = time.time()
                    tl = 80
            driver.drive(lights)
            if button.down:
                driver.set_params()
            if button.up:
                start = time.time()
            if time.time() - start > tl:
                to_search = True
                if to_start:
                    drop_condition(lights)
            time.sleep(0.01)
    except KeyboardInterrupt:
        driver.stop()


def main():
    setup()
    loop()


if __name__ == "__main__":
    main()
