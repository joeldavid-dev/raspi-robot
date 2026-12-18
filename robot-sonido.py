from bluedot import BlueDot
from gpiozero import PWMLED
from gpiozero import Robot
import RPi.GPIO as GPIO
import time
import threading
import picamera
import io
import socket
import struct
import pygame

# Declaraciones
led = PWMLED(14)
estLamp = False
bd=BlueDot(cols=5, rows=3)
robot = Robot(left=(15,18), right=(23,24))

# Inicializar pygame
pygame.init()

# Cargar el sonido
sonidoBaile = pygame.mixer.Sound('/home/robot/Desktop/raspi-robot/sounds/Fiesta-bot.wav')
sonidoNop = pygame.mixer.Sound('/home/robot/Desktop/raspi-robot/sounds/Nop.wav')
lero_lero = pygame.mixer.Sound('/home/robot/Desktop/raspi-robot/sounds/Lero-lero.wav')

# Configuración del servidor de transmisión
HOST = '0.0.0.0'  # Dirección IP del servidor (0.0.0.0 para cualquier interfaz)
PORT = 8000      # Puerto de comunicación

    
# Encendido y apagado de lampara
def lamp_on():
	for val in range(0,11):
		led.value = val/10
		time.sleep(0.03)

def lamp_off():
	for val in range(10,-1, -1):
		led.value = val/10
		time.sleep(0.03)

# Movimiento predefinidos
def emocion():
	# Reproducir el sonido
	sonidoNop.play()
	for i in range(4):
		robot.left()
		time.sleep(0.1)
		robot.right()
		time.sleep(0.1)
	robot.stop()

def baile():
	# Reproducir el sonido
	sonidoBaile.play()
	for i in range(10):
		lampara()
		robot.forward()
		time.sleep(0.1)
		robot.stop()
		time.sleep(0.05)
		robot.right()
		time.sleep(0.1)
		robot.stop()
		time.sleep(0.05)
		lampara()
		robot.backward()
		time.sleep(0.1)
		robot.stop()
		time.sleep(0.05)
		robot.left()
		time.sleep(0.1)
		robot.stop()
		time.sleep(0.05)
	
# Bluedot
def lampara():
	global estLamp
	if (estLamp):
		lamp_off()
		estLamp = False
	else:
		lamp_on()
		estLamp = True

def burlar():
	# Reproducir el sonido
	lero_lero.play()
	
def retrocede():
	time.sleep(0.1)
	robot.backward()
	time.sleep(0.3)
	robot.stop()
	
# Distancia mínima (cm) antes de considerar que hay un obstáculo
DISTANCIA_MINIMA = 20

avanzando = False
hilo_vigilancia = None

def hay_obstaculo():
	distancia = obtener_distancia()
	# None = sin eco (nada dentro del alcance del sensor)
	return distancia is not None and distancia <= DISTANCIA_MINIMA

def esquivar():
	robot.stop()
	emocion()
	retrocede()

def vigilar_obstaculos():
	# Revisa el sensor continuamente mientras el robot avanza
	global avanzando
	while avanzando:
		if hay_obstaculo():
			avanzando = False
			esquivar()
			return
		time.sleep(0.05)

def up():
	global avanzando, hilo_vigilancia
	if hay_obstaculo():
		esquivar()
		return
	avanzando = True
	robot.forward()
	if hilo_vigilancia is None or not hilo_vigilancia.is_alive():
		hilo_vigilancia = threading.Thread(target=vigilar_obstaculos, daemon=True)
		hilo_vigilancia.start()

def down():
	global avanzando
	avanzando = False
	robot.backward()

def left():
	global avanzando
	avanzando = False
	robot.left()

def right():
	global avanzando
	avanzando = False
	robot.right()

def stop():
	global avanzando
	avanzando = False
	robot.stop()

# Configuracion de Bluedot para mostrar varios botones en la app
bd[0,0].visible = False
bd[2,0].visible = False
bd[0,2].visible = False
bd[2,2].visible = False
bd[1,1].visible = False
bd[4,0].visible = False
bd[4,2].visible = False

bd[1,0].when_pressed = up
bd[1,2].when_pressed = down
bd[0,1].when_pressed = left
bd[2,1].when_pressed = right

bd[4,1].color = "red"
bd[4,1].when_pressed = lampara
bd[3,0].color = "green"
bd[3,0].when_pressed = emocion
bd[3,2].color = "green"
bd[3,2].when_pressed = baile

bd[3,1].color = "orange"
bd[3,1].when_pressed = burlar

bd.when_released=stop

# Sensor de distancia
GPIO.setmode(GPIO.BCM)
 
TRIG = 3
ECHO = 4
 
# Tiempo máximo de espera del eco (0.03 s ≈ 5 m, más que el alcance del sensor)
TIEMPO_MAX_ECO = 0.03

GPIO.setup(TRIG,GPIO.OUT)
GPIO.setup(ECHO,GPIO.IN)

# Evita que dos hilos usen el sensor al mismo tiempo
candado_sensor = threading.Lock()

def obtener_distancia():
	# Regresa la distancia en cm, o None si no hubo eco a tiempo
	with candado_sensor:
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

# Inicializar la cámara
camera = picamera.PiCamera()
camera.resolution = (640, 480)

# Iniciar la transmisión de video
server_socket = socket.socket()
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind((HOST, PORT))
server_socket.listen(0)

try:
	# Si el cliente se desconecta, se espera una nueva conexión
	while True:
		print("Esperando conexión para la transmisión...")
		cliente, direccion = server_socket.accept()
		print("Transmitiendo a", direccion[0])
		connection = cliente.makefile('wb')
		try:
			while True:
				# Capturar un fotograma del video y transmitirlo
				stream = io.BytesIO()
				camera.capture(stream, format='jpeg', use_video_port=True)
				image = stream.getvalue()

				# Enviar el tamaño del fotograma y después el fotograma
				connection.write(struct.pack('<L', len(image)))
				connection.write(image)
				connection.flush()
		except (BrokenPipeError, ConnectionResetError):
			print("Cliente desconectado")
		finally:
			try:
				connection.close()
			except OSError:
				pass
			cliente.close()
finally:
	robot.stop()
	server_socket.close()
	camera.close()
	GPIO.cleanup()
