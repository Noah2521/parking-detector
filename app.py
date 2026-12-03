import os
import time

from flask import Flask, jsonify, request, abort, render_template

NUM_SPOTS = 5
STALE_AFTER = 300
API_KEY = os.environ.get("PARKING_API_KEY", "change-me")

app = Flask(__name__)

spots = {}  # format: {spot_id: {"occupied": bool, "updated_at": float}}


#Function that checks statuses of each parking spot and returns list of statuses
@app.get("/api/spots")
def list_spots():
    now = time.time()
    result = []

    #Checks the status of each parking spot and returns a list of their statuses with their given timee stamps. 
    #If a spot has not been updated within the STALE_AFTER time, it is marked as "unknown". Otherwise, it is marked as "occupied" or "free" based on its current state.
    for i in range(NUM_SPOTS):
        s = spots.get(i)
        if s is None or now - s["updated_at"] > STALE_AFTER:
            status = "unknown"
        else:
            status = "occupied" if s["occupied"] else "free"
        result.append({"id": i, "status": status})
    return jsonify(result)

#Checks correct API key, id range, and data type of the request body. If all checks pass, it updates the status of the specified parking spot in the spots dictionary and returns a JSON response with the updated status.
@app.post("/api/spots/<int:spot_id>")
def update_spot(spot_id):
    if request.headers.get("X-API-Key") != API_KEY:
        abort(401)
    if not 0 <= spot_id < NUM_SPOTS:
        abort(404)
    data = request.get_json(silent=True) or {}
    if not isinstance(data.get("occupied"), bool):
        abort(400)
    spots[spot_id] = {"occupied": data["occupied"], "updated_at": time.time()}
    return jsonify(id=spot_id, occupied=data["occupied"])


@app.get("/")
def index():
    now = time.time()
    student_count = 0
    for i in range(NUM_SPOTS):
            s = spots.get(i)
            if s is None or now - s["updated_at"] > STALE_AFTER:
                status = "unknown"
            else:
                if s["occupied"]:
                    status = "occupied" 
                    student_count += 1
                else:
                    status = "free"
    occupied_list = [info["occupied"] for info in spots.values()]
    # pass in avail parking, total parking, and bool list for all parkings
    return render_template("index.html", student_count=student_count, student_total=NUM_SPOTS, bool_list=occupied_list)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)