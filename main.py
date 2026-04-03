import logging
import time
import cflib.crtp
from cflib.crazyflie import Crazyflie
from cflib.crazyflie.syncCrazyflie import SyncCrazyflie
from cflib.crazyflie.log import LogConfig
from cflib.positioning.motion_commander import MotionCommander

URI = "radio://0/80/2M/E7E7E7E701"
DEFAULT_HEIGHT = 0.5

logging.basicConfig(level=logging.ERROR)

latest_rpy = {'roll': 0.0, 'pitch': 0.0, 'yaw': 0.0}


def log_rpy_callback(timestamp, data, logconf):
    latest_rpy['roll'] = data['stabilizer.roll']
    latest_rpy['pitch'] = data['stabilizer.pitch']
    latest_rpy['yaw'] = data['stabilizer.yaw']


def main():
    cflib.crtp.init_drivers()

    with SyncCrazyflie(URI, cf=Crazyflie(rw_cache='./cache')) as scf:
        log_conf = LogConfig(name='RPY', period_in_ms=100)
        log_conf.add_variable('stabilizer.roll', 'float')
        log_conf.add_variable('stabilizer.pitch', 'float')
        log_conf.add_variable('stabilizer.yaw', 'float')
        scf.cf.log.add_config(log_conf)
        log_conf.data_received_cb.add_callback(log_rpy_callback)
        log_conf.start()

        mc = None

        while True:
            cmd_input = input("Command: ").strip().split()
            if not cmd_input:
                continue

            cmd = cmd_input[0].lower()

            # Q1: Read and display roll, pitch, yaw
            if cmd == 'i':
                time.sleep(0.1)
                print(f"Roll: {latest_rpy['roll']:.2f}, Pitch: {latest_rpy['pitch']:.2f}, Yaw: {latest_rpy['yaw']:.2f}")

            # Q2: Take off
            elif cmd == 's':
                mc = MotionCommander(scf, default_height=DEFAULT_HEIGHT)
                mc.take_off()

            # Q3: Move up x meters
            elif cmd == 'u':
                mc.up(float(cmd_input[1]))

            # Q4: Move down x meters
            elif cmd == 'd':
                mc.down(float(cmd_input[1]))

            # Q5: Move forward x meters
            elif cmd == 'f':
                mc.forward(float(cmd_input[1]))

            # Q6: Move backward x meters
            elif cmd == 'b':
                mc.back(float(cmd_input[1]))

            # Q7: Yaw left x degrees
            elif cmd == 'l':
                mc.turn_left(float(cmd_input[1]))

            # Q8: Yaw right x degrees
            elif cmd == 'r':
                mc.turn_right(float(cmd_input[1]))

            # Q9: Land
            elif cmd == 'n':
                mc.land()
                mc = None

            elif cmd == 'q':
                if mc is not None:
                    mc.land()
                break

        log_conf.stop()


if __name__ == '__main__':
    main()
