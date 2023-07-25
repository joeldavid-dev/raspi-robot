from bluedot import BlueDot
from gpiozero import PWMLED
from gpiozero import Robot
import RPi.GPIO as GPIO
import time
from signal import pause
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
#API_TOKEN= '5835804700:AAHxIHZQtBILPLvTmaDlnlr1URRXrEuQgkA'

# Inicializar pygame
pygame.init()

# Cargar el sonido
sonidoBaile = pygame.mixer.Sound('./sounds/Fiesta-bot.wav')
sonidoNop = pygame.mixer.Sound('./sounds/Nop.wav')
notif_up = pygame.mixer.Sound('./sounds/Notif-up.wav')
notif_down = pygame.mixer.Sound('./sounds/Notif-down.wav')
lero_lero = pygame.mixer.Sound('./sounds/Lero-lero.wav')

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
	for i in range(13):
		lampara()
		robot.forward()
		time.sleep(0.1)
		robot.stop()
		time.sleep(0.05)
		robot.right()
		time.sleep(0.1)
		robot.stop()
		time.sleep(0.05)
		robot.backward()
		time.sleep(0.1)
		robot.stop()
		time.sleep(0.05)
		robot.left()
		time.sleep(0.1)
	emocion()
	
# Bluedot
def lampara():
	global estLamp
	if (estLamp):
		# Reproducir el sonido
		notif_down.play()
		lamp_off()
		estLamp = False
	else:
		# Reproducir el sonido
		notif_up.play()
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
	
def up():
	distancia = obtener_distancia()
	if (distancia <= 20):
		robot.stop()
		emocion()
		retrocede()
	else:
		robot.forward()

def down():
	robot.backward()
	
def left():
	robot.left()

def right():
	robot.right()
		
def stop():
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
 
GPIO.setup(TRIG,GPIO.OUT)
GPIO.setup(ECHO,GPIO.IN)

def obtener_distancia():
	GPIO.output(TRIG, True)
	time.sleep(0.00001)
	GPIO.output(TRIG, False)
	 
	while GPIO.input(ECHO) == False:
		start = time.time()
	 
	while GPIO.input(ECHO) == True:
		end = time.time()
	 
	sig_time = end-start
	 
	#CM:
	distance = sig_time / 0.000058
	 
	#inches:
	#distance = sig_time / 0.000148
	
	return distance

# Inicializar la cámara
camera = picamera.PiCamera()
camera.resolution = (640, 480)

# Iniciar la transmisión de video
server_socket = socket.socket()
server_socket.bind((HOST, PORT))
server_socket.listen(0)

print("Esperando conexión para la transmisión...")

connection = server_socket.accept()[0].makefile('wb')
try:
    while True:
        # Capturar un fotograma del video y transmitirlo
        stream = io.BytesIO()
        camera.capture(stream, format='jpeg', use_video_port=True)
        stream.seek(0)
        image = stream.read()

        # Enviar el tamaño del fotograma
        connection.write(struct.pack('<L', len(image)))
        connection.flush()

        # Enviar el fotograma en paquetes de 1024 bytes
        connection.write(image)
        connection.flush()

finally:
    connection.close()
    server_socket.close()
    
bot.polling()

pause()
