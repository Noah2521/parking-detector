#Simulates the Pi's parking sensor by POSTing to the backend.
#Run app.py first and then run the following in a different terminal after to start pings:
#  export PARKING_API_KEY="change-me"      # must match the server

#Then run either of the following commands in the terminal:

#  python simulate_sensor.py               # random mode: all 5 spots flip randomly

#           OR

#  python simulate_sensor.py manual        # manual mode: type "<spot> occupied" or "<spot> open"

import os
import random
import sys
import time

import requests

SERVER = os.environ.get("SERVER", "http://localhost:8000")
API_KEY = os.environ.get("PARKING_API_KEY", "change-me")
NUM_SPOTS = 5
HEARTBEAT = 30  # seconds; keeps spots from going "unknown"

HEADERS = {"X-API-Key": API_KEY}

#Function for sending the status of a parking spot to the backend server. 
#Takes spot ID and occupancy status as parameters, constructs a POST request with headers and JSON payload, and sends it to the server.
def send(spot_id, occupied):
    try: 
        r = requests.post( #Post request to backend
            f"{SERVER}/api/spots/{spot_id}",
            json={"occupied": occupied},
            headers=HEADERS,
            timeout=5,
        )
        r.raise_for_status()
        print(f"spot {spot_id} -> {'OCCUPIED' if occupied else 'OPEN'} (sent)") #outputs send successful message
    except requests.RequestException as e:
        print(f"spot {spot_id}: send failed: {e}") #outputs send failed message

#Takes input from user to set parking spot status manually. Format is "<spot> occupied" or "<spot> open". If input is invalid, it prompts user with an example of correct input format.
def manual_mode():
    print("Commands: '<spot> occupied' or '<spot> open'  (Ctrl+C to quit)")
    while True:
        line = input("> ").split()
        if len(line) != 2 or not line[0].isdigit() or line[1] not in ("occupied", "open"): #Outputs example line if user input is invalid.
            print("Example: 2 occupied")
            continue
        send(int(line[0]), line[1] == "occupied")

#Randomly flips the status of parking spots and sends updates to the backend server. Occasionally flips one random spot to simulate a car arriving or leaving.
#Sends a heartbeat for spots that haven't reported recently to keep them from going "unknown".
def random_mode():
    states = {i: False for i in range(NUM_SPOTS)} #All spots are set to False initially
    last_sent = {i: 0 for i in range(NUM_SPOTS)} #Time tracking, set to 0 initially
    while True:
        # Occasionally flip one random spot, like a car arriving/leaving
        if random.random() < 0.4:
            i = random.randrange(NUM_SPOTS)
            states[i] = not states[i]
            send(i, states[i]) #Send updated status
            last_sent[i] = time.time() #Set time last sent
        # Heartbeat for spots that haven't reported recently
        for i in range(NUM_SPOTS): #Check if the time since last sent is greater than HEARTBEAT, if so send the current state to keep it from going "unknown"
            if time.time() - last_sent[i] > HEARTBEAT:
                send(i, states[i])
                last_sent[i] = time.time()
        time.sleep(10)


if __name__ == "__main__":
    try:
        if len(sys.argv) > 1 and sys.argv[1] == "manual":
            manual_mode()
        else:
            random_mode()
    except KeyboardInterrupt:
        print("\nSimulation stopped.")
