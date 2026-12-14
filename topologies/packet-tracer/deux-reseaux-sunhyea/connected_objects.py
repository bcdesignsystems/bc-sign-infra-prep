"""
Connected objects (IoT) described with Python classes.

Idea: I am the CREATOR of the object. Like a manufacturer, I first make the
components (CPU, memory, storage, ports, sensors), then I assemble them into
a machine. A laptop and a smart thermostat are built the same way: only the
components and the behaviour change.

Run:  python connected_objects.py
"""
import json
import random
from datetime import datetime


# ===========================================================================
# 1. THE COMPONENTS (the "chips" and parts)
# ===========================================================================
class CPU:
    def __init__(self, brand, model, cores, frequency_mhz):
        self.brand = brand
        self.model = model
        self.cores = cores
        self.frequency_mhz = frequency_mhz

    def __str__(self):
        if self.frequency_mhz >= 1000:
            speed = f"{self.frequency_mhz / 1000:.1f} GHz"
        else:
            speed = f"{self.frequency_mhz} MHz"
        return f"{self.brand} {self.model}, {self.cores} cores @ {speed}"


class Memory:
    """RAM: fast, temporary. Erased when the machine is switched off."""
    def __init__(self, size_mb, kind):
        self.size_mb = size_mb
        self.kind = kind

    def __str__(self):
        return f"{readable(self.size_mb)} {self.kind}"


class Storage:
    """Disk / flash: slower, permanent. Keeps data when switched off."""
    def __init__(self, kind, capacity_mb):
        self.kind = kind
        self.capacity_mb = capacity_mb
        self.used_mb = 0

    def free_mb(self):
        return self.capacity_mb - self.used_mb

    def write(self, size_mb):
        if size_mb > self.free_mb():
            raise ValueError(f"not enough space ({readable(self.free_mb())} free)")
        self.used_mb += size_mb

    def __str__(self):
        return f"{self.kind} {readable(self.capacity_mb)} ({readable(self.used_mb)} used)"


class Port:
    """A physical or wireless connector: USB-C, HDMI, RJ45, Wi-Fi..."""
    def __init__(self, kind, wireless=False):
        self.kind = kind
        self.wireless = wireless
        self.plugged = None             # what is connected to it

    def plug(self, thing):
        self.plugged = thing

    def __str__(self):
        state = f"-> {self.plugged}" if self.plugged else "(free)"
        return f"{self.kind} {state}"


class Sensor:
    """What makes an object 'smart': it measures the real world."""
    def __init__(self, kind, unit, minimum, maximum):
        self.kind = kind
        self.unit = unit
        self.minimum = minimum
        self.maximum = maximum

    def read(self):
        # A real sensor reads electricity from a chip; here we simulate a value.
        return round(random.uniform(self.minimum, self.maximum), 1)

    def __str__(self):
        return f"{self.kind} sensor ({self.minimum}-{self.maximum} {self.unit})"


def readable(size_mb):
    """1024 MB -> '1 GB', 0.5 MB -> '512 KB'."""
    if size_mb >= 1024:
        return f"{size_mb / 1024:g} GB"
    if size_mb >= 1:
        return f"{size_mb:g} MB"
    return f"{size_mb * 1024:g} KB"


# ===========================================================================
# 2. THE PARENT CLASS: what EVERY machine has
# ===========================================================================
class Machine:
    def __init__(self, name, cpu, memory, storage, ports):
        self.name = name
        self.cpu = cpu                  # composition: a Machine HAS a CPU
        self.memory = memory
        self.storage = storage
        self.ports = ports
        self.is_on = False
        self.ip = None

    def power_on(self):
        print(f"[{self.name}] Power on...")
        print(f"[{self.name}]   CPU check     : {self.cpu}")
        print(f"[{self.name}]   Memory check  : {self.memory}")
        print(f"[{self.name}]   Storage check : {self.storage}")
        self.is_on = True
        print(f"[{self.name}] Ready.")

    def connect(self, network_name, ip):
        if not self.is_on:
            print(f"[{self.name}] Cannot connect: the machine is off.")
            return
        network_port = next((p for p in self.ports
                             if p.kind in ("Wi-Fi", "Ethernet RJ45")), None)
        if network_port is None:
            print(f"[{self.name}] Cannot connect: no network port.")
            return
        network_port.plug(network_name)
        self.ip = ip
        print(f"[{self.name}] Connected to '{network_name}' by {network_port.kind}, IP {ip}")

    def specs(self):
        print(f"--- {self.name} ({type(self).__name__}) ---")
        print(f"  CPU     : {self.cpu}")
        print(f"  Memory  : {self.memory}")
        print(f"  Storage : {self.storage}")
        print(f"  Ports   : " + " | ".join(str(p) for p in self.ports))


# ===========================================================================
# 3. THE CHILDREN: each kind of machine adds what makes it different
# ===========================================================================
class Computer(Machine):
    def __init__(self, name, cpu, memory, storage, ports, operating_system, screen_inches):
        super().__init__(name, cpu, memory, storage, ports)
        self.operating_system = operating_system
        self.screen_inches = screen_inches
        self.apps = []
        self.storage.write(30 * 1024)   # the OS itself takes ~30 GB

    def install(self, app_name, size_mb):
        try:
            self.storage.write(size_mb)
            self.apps.append(app_name)
            print(f"[{self.name}] Installed {app_name} ({readable(size_mb)})")
        except ValueError as error:
            print(f"[{self.name}] Cannot install {app_name}: {error}")

    def specs(self):
        super().specs()
        print(f"  OS      : {self.operating_system}, screen {self.screen_inches}\"")
        print(f"  Apps    : {', '.join(self.apps) or 'none'}")


class IoTDevice(Machine):
    """A small connected object: tiny chip, sensors, sends data to the cloud."""
    def __init__(self, name, cpu, memory, storage, ports, sensors, battery_percent):
        super().__init__(name, cpu, memory, storage, ports)
        self.sensors = sensors
        self.battery_percent = battery_percent

    def measure(self):
        return {s.kind: s.read() for s in self.sensors}

    def send_to_cloud(self, server):
        if self.ip is None:
            print(f"[{self.name}] Not connected: data kept for later.")
            return
        message = {
            "device": self.name,
            "ip": self.ip,
            "time": datetime(2026, 12, 13, 9, 0).isoformat(),
            "battery": self.battery_percent,
            "measures": self.measure(),
        }
        self.battery_percent -= 1       # sending by Wi-Fi costs energy
        print(f"[{self.name}] Sending to {server}:")
        print("    " + json.dumps(message))

    def specs(self):
        super().specs()
        print(f"  Sensors : " + " | ".join(str(s) for s in self.sensors))
        print(f"  Battery : {self.battery_percent} %")


# ===========================================================================
# 4. I AM THE MANUFACTURER: I assemble two objects
# ===========================================================================
if __name__ == "__main__":
    random.seed(1)                      # same "random" values at each run

    laptop = Computer(
        name="Laptop-Intern",
        cpu=CPU("Intel", "Core i5-1335U", cores=10, frequency_mhz=4600),
        memory=Memory(16 * 1024, "DDR4"),
        storage=Storage("SSD", 512 * 1024),
        ports=[Port("USB-C"), Port("USB-A"), Port("HDMI"),
               Port("Ethernet RJ45"), Port("Wi-Fi", wireless=True)],
        operating_system="Windows 11",
        screen_inches=15.6,
    )

    thermostat = IoTDevice(
        name="Thermostat-Salle1",
        cpu=CPU("Espressif", "ESP32", cores=2, frequency_mhz=240),
        memory=Memory(0.5, "SRAM"),                  # 512 KB!
        storage=Storage("Flash", 4),                 # 4 MB!
        ports=[Port("Wi-Fi", wireless=True), Port("Micro-USB")],
        sensors=[Sensor("temperature", "C", 18, 24),
                 Sensor("humidity", "%", 35, 60)],
        battery_percent=87,
    )

    print("=" * 70)
    print("1. SPECIFICATIONS")
    print("=" * 70)
    laptop.specs()
    print()
    thermostat.specs()

    print("\n" + "=" * 70)
    print("2. LIFE OF THE OBJECTS")
    print("=" * 70)
    thermostat.send_to_cloud("cloud.example.com")     # still off -> refused
    print()
    laptop.power_on()
    laptop.connect("Reseau interne", "192.168.10.11")
    laptop.install("Cisco Packet Tracer", 1024)
    laptop.install("Python 3.14", 100)
    print()
    thermostat.power_on()
    thermostat.connect("Reseau interne", "192.168.10.50")
    thermostat.send_to_cloud("cloud.example.com")
    thermostat.send_to_cloud("cloud.example.com")
    print()
    print("Can the thermostat install Packet Tracer? Its flash is only 4 MB:")
    thermostat.storage.used_mb = 1                    # its firmware uses 1 MB
    try:
        thermostat.storage.write(1024)
    except ValueError as error:
        print(f"[{thermostat.name}] No: {error}")

    print("\n" + "=" * 70)
    print("3. COMPARISON")
    print("=" * 70)
    print(f"{'':<10}{'Laptop':>18}{'Thermostat':>18}")
    print(f"{'CPU':<10}{laptop.cpu.frequency_mhz:>14} MHz{thermostat.cpu.frequency_mhz:>14} MHz")
    print(f"{'RAM':<10}{readable(laptop.memory.size_mb):>18}{readable(thermostat.memory.size_mb):>18}")
    print(f"{'Storage':<10}{readable(laptop.storage.capacity_mb):>18}"
          f"{readable(thermostat.storage.capacity_mb):>18}")
    print(f"{'Sensors':<10}{0:>18}{len(thermostat.sensors):>18}")
