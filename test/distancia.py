import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)

TRIG = 19
ECHO = 26

# Tiempo máximo de espera del eco (0.03 s ≈ 5 m, más que el alcance del sensor)
TIEMPO_MAX_ECO = 0.03

GPIO.setup(TRIG,GPIO.OUT)
GPIO.setup(ECHO,GPIO.IN)

def obtener_distancia():
	GPIO.output(TRIG, True)
	time.sleep(0.00001)
	GPIO.output(TRIG, False)

	# Esperar a que empiece el eco, sin quedarse trabado si el sensor no responde
	limite = time.time() + TIEMPO_MAX_ECO
	start = time.time()
	while GPIO.input(ECHO) == False:
		start = time.time()
		if start > limite:
			return None

	# Medir cuánto dura el eco
	end = start
	while GPIO.input(ECHO) == True:
		end = time.time()
		if end - start > TIEMPO_MAX_ECO:
			return None

	#CM:
	return (end - start) / 0.000058
	#inches:
	#return (end - start) / 0.000148

try:
	while True:
		distance = obtener_distancia()
		if distance is None:
			print('Sin lectura (fuera de alcance o sensor sin respuesta)')
		else:
			print('Distance: {:.1f} centimeters'.format(distance))
		time.sleep(1)
except KeyboardInterrupt:
	pass
finally:
	GPIO.cleanup()
