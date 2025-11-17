import sys
import time
from threading import Event

from cflib.crtp import init_drivers
from cflib.crazyflie import Crazyflie

URI = 'udp://192.168.43.42'  # Your Crazyflie UDP address

PID_PARAMS = {
    'roll':   ['pid_attitude.roll_kp',   'pid_attitude.roll_ki',   'pid_attitude.roll_kd'],
    'pitch':  ['pid_attitude.pitch_kp',  'pid_attitude.pitch_ki',  'pid_attitude.pitch_kd'],
    'yaw':    ['pid_attitude.yaw_kp',    'pid_attitude.yaw_ki',    'pid_attitude.yaw_kd'],
}

def print_pid_params(cf):
    print("\nCurrent PID values (Attitude):")
    for axis, params in PID_PARAMS.items():
        values = [cf.param.get_value(p) for p in params]
        print(f"{axis.capitalize()}: Kp={values[0]}, Ki={values[1]}, Kd={values[2]}")

def set_pid_params(cf, axis, kp, ki, kd):
    params = PID_PARAMS[axis]
    cf.param.set_value(params[0], str(kp))
    cf.param.set_value(params[1], str(ki))
    cf.param.set_value(params[2], str(kd))
    print(f"Updated {axis.capitalize()} PID to Kp={kp}, Ki={ki}, Kd={kd}")

class PIDTuner:
    def __init__(self, uri):
        self.uri = uri
        self.cf = Crazyflie(rw_cache='./cache')
        self.connected_event = Event()
        self.setup_callbacks()

    def setup_callbacks(self):
        self.cf.connected.add_callback(self.on_connected)
        self.cf.connection_failed.add_callback(self.on_connection_failed)
        self.cf.connection_lost.add_callback(self.on_connection_lost)

    def on_connected(self, uri):
        print(f"Connected to {uri}\n")
        self.connected_event.set()

    def on_connection_failed(self, uri, msg):
        print(f"Connection failed to {uri}: {msg}")
        self.connected_event.set()
        sys.exit(1)

    def on_connection_lost(self, uri, msg):
        print(f"Connection lost to {uri}: {msg}")
        sys.exit(1)

    def connect(self):
        print(f"Connecting to {self.uri}...")
        self.cf.open_link(self.uri)
        self.connected_event.wait()

    def disconnect(self):
        self.cf.close_link()

    def tune_pids(self):
        while True:
            print_pid_params(self.cf)
            print("\nSelect axis to tune (roll, pitch, yaw) or 'q' to quit:")
            axis = input().strip().lower()
            if axis == 'q':
                break
            if axis not in PID_PARAMS:
                print("Invalid axis. Try again.")
                continue

            try:
                kp = float(input(f"Enter new Kp for {axis}: "))
                ki = float(input(f"Enter new Ki for {axis}: "))
                kd = float(input(f"Enter new Kd for {axis}: "))
                set_pid_params(self.cf, axis, kp, ki, kd)
            except Exception as e:
                print(f"Invalid input: {e}")

    def run(self):
        init_drivers()
        self.connect()
        try:
            self.tune_pids()
        finally:
            self.disconnect()
            print("Disconnected.")

if __name__ == "__main__":
    PIDTuner(URI).run()