asset_id = "A001"
sensor_count = 3
temperature = 82.5
is_valid = True
failure_date = None

print("Python Variables and Data Types")
print()

print("Asset ID:", asset_id, type(asset_id))
print("Sensor count:", sensor_count, type(sensor_count))
print("Temperature:", temperature, type(temperature))
print("Valid reading:", is_valid, type(is_valid))
print("Failure date:", failure_date, type(failure_date))

readings = "7.5"
vib_reading = float(readings)

print()

print("Type Conversion")
print("Before:", readings, type(readings))
print("After:", vib_reading, type(vib_reading))

vib_limit = 7.1
exceeds_limit = vib_reading > vib_limit

print()

print("Manufacturing Example")
print("Vibration reading:", vib_reading)
print("Vibration limit:", vib_limit)
print("Exceeds limit:", exceeds_limit)
