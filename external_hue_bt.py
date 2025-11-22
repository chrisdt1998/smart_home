import asyncio
from bleak import BleakScanner
import HueBLE


async def main():
	# ~ devices = await BleakScanner.discover()
	# ~ print(devices)
	# Address of light to connect to
	main_light = "E3:74:0B:80:71:3D"
	bedsde_light = "E4:12:38:2D:A2:51"
	lights = [('main_light', 'E3:74:0B:80:71:3D'), ('bedside light', 'E4:12:38:2D:A2:51')]
	light_objects = []

	for light in lights:
		print(f"Connecting to light {light[0]}")
		# Obtain the BLEDevice from bleak
		device = await BleakScanner.find_device_by_address(light[1])

		# Initialize the light object
		light_obj = HueBLE.HueBleLight(device)
		light_objects.append(light_obj)
		await light_obj.connect()

	for light, light_obj in zip(lights, light_objects):

		# Optionally we could call connect but it will be called automatically
		# on the first request to the light. You might want to call this if
		# you want to subscribe to state changes without changing the lights state.
		# await light_obj.connect()
		print(f"Turning off light {light[0]}")
		# Will automatically connect to the light and turn it off
		await light_obj.set_power(False)

	# Wait
	await asyncio.sleep(5)

	for light, light_obj in zip(lights, light_objects):
		print(f"Turning on light {light[0]}")
		# Turn the light back on again
		await light_obj.set_power(True)

if __name__ == "__main__":
	asyncio.run(main())
