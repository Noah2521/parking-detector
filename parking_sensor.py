from gpiozero import DigitalInputDevice
from datetime import datetime
from pathlib import Path
import csv
from time import sleep

sensor = DigitalInputDevice(17)
log_file = Path.home() / "parking-sensor" / "sensor_log.csv"

if not log_file.exists():
    with open(log_file, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["timestamp", "status"])

last_status = None

try:
    while True:
        status = "OCCUPIED" if sensor.value else "OPEN"

        if status != last_status:
            timestamp = datetime.now().isoformat(timespec="seconds")

            print(f"{timestamp} | {status}", flush=True)

            with open(log_file, "a", newline="") as file:
                writer = csv.writer(file)
                writer.writerow([timestamp, status])

            last_status = status

        sleep(1)

except KeyboardInterrupt:
    print("\nTest stopped.")

finally:
    sensor.close()
