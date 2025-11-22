import asyncio
from quart import Quart, request, jsonify
from bleak import BleakScanner
import HueBLE

app = Quart(__name__)

# Global variable to store connected light objects
light_objects = {}


# Function to initialize and connect to lights
async def initialize_lights():
	global light_objects
	
	lights = [
		('main_light', 'E3:74:0B:80:71:3D'),
		('bedside_light', 'E4:12:38:2D:A2:51')
	]

	for light_name, address in lights:
		print(f"Connecting to {light_name} ({address})...")
		device = await BleakScanner.find_device_by_address(address)
		if device is None:
			print(f"Failed to find device: {address}")
			continue

		light_obj = HueBLE.HueBleLight(device)
		await light_obj.connect()
		light_objects[light_name] = light_obj
		print(f"{light_name} connected.")

# Function to turn lights on or off
async def turn_on_off_lights():
	global light_objects
	for light_name, light_obj in light_objects.items():
		if not light_obj.connected:
			print(f'Reconnecting to {light_name}')
			# Reconnect the lights incase of disconnect.
			await light_obj.connect()
			print(f'{light_name} connected.')
		try:
			state = not light_obj.power_state
			print(f"Turning {'on' if state else 'off'} {light_name}")
			await light_obj.set_power(state)
		except Exception as e:
			print(f"Error controlling {light_name}: {e}")

# HTTP endpoint to toggle lights
@app.route('/execute', methods=['POST'])
async def execute():
	if request.is_json:
		data = await request.get_json()
		state = data.get("state")
		if state != "movement_detected":
			return jsonify({"error": "Invalid state. Expected movement_detected"}), 400

		await turn_on_off_lights()
		return jsonify({"status": "success", "message": f"Lights turned on/off accordingly"}), 200
	else:
		return jsonify({"error": "Request must be JSON"}), 400

# Background task to initialize lights at startup
@app.before_serving
async def startup():
	print("Initializing lights...")
	await initialize_lights()
	print("Lights initialized.")

@app.after_serving
async def cleanup():
	global light_objects
	print("Disconnecting lights...")
	for light_name, light_obj in light_objects.items():
		try:
			await light_obj.disconnect()
			print(f"{light_name} disconnected.")
		except Exception as e:
			print(f"Error disconnecting {light_name}: {e}")
	print("Cleanup complete.")

if __name__ == '__main__':
	app.run(host='0.0.0.0', port=5000)
