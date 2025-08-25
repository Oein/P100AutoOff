
from flask import Flask, jsonify
from PyP100 import PyP100
import os
import threading
import time

app = Flask(__name__)

PLUG_IP = os.getenv("TAPO_PLUG_IP", "")
USERNAME = os.getenv("TAPO_USERNAME", "")
PASSWORD = os.getenv("TAPO_PASSWORD", "")

lastFetched = None
lastFetched_lock = threading.Lock()

def get_p100():
	p100 = PyP100.P100(PLUG_IP, USERNAME, PASSWORD)
	p100.handshake()
	p100.login()
	return p100

def turn_on_p100():
	try:
		p100 = get_p100()
		p100.turnOn()
	except Exception as e:
		print("Error turning on:", e)

def turn_off_p100():
	try:
		p100 = get_p100()
		p100.turnOff()
	except Exception as e:
		print("Error turning off:", e)

def monitor():
	global lastFetched
	while True:
		time.sleep(10)
		with lastFetched_lock:
			if lastFetched is not None:
				elapsed = time.time() - lastFetched
				if elapsed > 600:
					turn_off_p100()
					lastFetched = None

@app.route('/tick', methods=['POST', 'GET'])
def tick():
	global lastFetched
	with lastFetched_lock:
		lastFetched = time.time()
	turn_on_p100()
	return jsonify({"lastFetched": lastFetched})

if __name__ == "__main__":
	threading.Thread(target=monitor, daemon=True).start()
	app.run(host="0.0.0.0", port=5120)