import asyncio
from bleak import BleakScanner, BleakClient

import logging


logging.basicConfig(level = logging.INFO)
logger = logging.getLogger(__name__)


# Credit: https://gist.github.com/shinyquagsire23/f7907fdf6b470200702e75a30135caf3
# ~ LIGHT_CHARACTERISTIC = "932c32bd-0000-47a2-835a-a8d455b859dd"
LIGHT_CHARACTERISTIC = "932c32bd-0002-47a2-835a-a8d455b859dd"
BRIGHTNESS_CHARACTERISTIC = "932c32bd-0003-47a2-835a-a8d455b859dd"
COLOR_CHARACTERISTIC = "932c32bd-0005-47a2-835a-a8d455b859dd"

# Maybe in the future...
TEMP_CHARACTERISTIC = "932c32bd-0004-47a2-835a-a8d455b859dd"


# Credit: https://github.com/npaun/philble/blob/master/philble/client.py
def convertRGB(rgb):
	scale = 0xff
	adjusted = [max(1, chan) for chan in rgb]
	total = sum(adjusted)
	adjusted = [int(round(chan/total * scale)) for chan in adjusted]
	return [0x1, adjusted[0], adjusted[2], adjusted[1]]

class HueDevice:
	client = None
	isOn = True
	
	def __init__(self, client):
		self.client = client
		
	async def connect(self):
		await self.client.connect()
		
	async def disconnect(self):
		await self.client.disconnect()
	
	async def discover_services(self):
		services = await self.client.get_services()
		for service in services:
			print(f"Service: {service.uuid}")
			for char in service.characteristics:
				print(f"  Characteristic: {char.uuid}: {char.properties}")

	def getAddress(self):
		return self.client.address
		
	async def setColor(self, color):
		await self.client.write_gatt_char(
			COLOR_CHARACTERISTIC,
			bytearray(
				convertRGB(color)
			)
		)
		
	async def setBrightness(self, brightness):
		# ~ await self.client.write_gatt_char(
			# ~ BRIGHTNESS_CHARACTERISTIC,
			# ~ bytearray(
				# ~ [
					# ~ brightness
				# ~ ]
			# ~ )
		# ~ )
		await self.client.write_gatt_char(COLOR_CHARACTERISTIC, bytearray([0x01, 127, 0, 255]))
		
	async def powerOn(self):
		self.isOn = True
		await self.client.write_gatt_char(LIGHT_CHARACTERISTIC, b"\x01")
		
	async def powerOff(self):
		self.isOn = False
		on_command = bytearray([0x00])
		# ~ logger.info(on_command)
		await self.client.write_gatt_char(LIGHT_CHARACTERISTIC, b"\x00")
		# ~ await self.client.write_gatt_char(LIGHT_CHARACTERISTIC, on_command, response=False)
		
	def isPoweredOn(self):
		return self.isOn


async def main():
	devices = await BleakScanner.discover()
	print(devices)
	for device in devices:
		if device.name == 'Bedroom lamp':
			await connect([device])
		# ~ if device.name == 'Bedside light':
			# ~ await connect([device])
	
async def doConnect(unpaired_device):
	addr = unpaired_device.address
	for i in range(30):            
		client = BleakClient(unpaired_device)
		device = HueDevice(client)
		try:
			logger.info("Connecting to: %s" % addr)   
			if not client.is_connected: 
				await device.connect()
			# ~ await device.discover_services()
			logger.info("Powering on...")        
			# ~ await device.powerOn()
			# ~ await device.powerOff()
			color = [127, 0, 255]
			await device.setColor(color)
		except:
			logger.info("Failed to connect to: %s, Try: %s" %
				(unpaired_device.name, i))
			continue                
		return device
	return None

async def connect(unpaired_devices):
	devices = []
	for unpaired_device in unpaired_devices:
		device = await doConnect(unpaired_device)
		if device:
			devices.append(device)
	return devices


if __name__ ==  '__main__':
	loop = asyncio.get_event_loop()
	loop.run_until_complete(main())
