from bluedot import BlueDot
from gpiozero import PWMLED
from gpiozero import Robot
import RPi.GPIO as GPIO
import time
from signal import pause
import telebot
import os
import picamera

# Declaraciones
led = PWMLED(14)
estLamp = False
bd=BlueDot(cols=5, rows=3)
robot = Robot(left=(15,18), right=(23,24))
API_TOKEN= '5835804700:AAHxIHZQtBILPLvTmaDlnlr1URRXrEuQgkA'
bot=telebot.TeleBot(API_TOKEN)
chat_id = 0

# Encendido y apagado de lampara
def lamp_on():
	for val in range(0,11):
		led.value = val/10
		time.sleep(0.03)
	#print("Lampara encendida")

def lamp_off():
	for val in range(10,-1, -1):
		led.value = val/10
		time.sleep(0.03)
	#print("Lampara apagada")

# Bluedot
def lampara():
	global estLamp
	if (estLamp):
		lamp_off()
		estLamp = False
	else:
		lamp_on()
		estLamp = True

def light_notif():
	lampara()
	lampara()
	lampara()
	lampara()
	lampara()
	lampara()
	
def retrocede():
	time.sleep(0.1)
	robot.backward()
	time.sleep(0.3)
	robot.stop()
	
def up():
	distancia = obtener_distancia()
	if (chat_id != 0):
		if (distancia <= 20):
			robot.stop()
			emocion()
			retrocede()
			bot.send_message(chat_id, "ADVERTENCIA el robot tiene un obstaculo a {} cm de distancia!".format(distancia))
		else:
			robot.forward()
	else:
		light_notif()

def down():
	if (chat_id != 0):
		robot.backward()
	else:
		light_notif()
	
def left():
	if (chat_id != 0):
		robot.left()
	else:
		light_notif()

def right():
	if (chat_id != 0):
		robot.right()
	else:
		light_notif()
		
def stop():
	robot.stop()

# Configuracion de Bluedot para mostrar varios botones en la app
bd[0,0].visible = False
bd[2,0].visible = False
bd[0,2].visible = False
bd[2,2].visible = False
bd[1,1].visible = False
bd[3,0].visible = False
bd[3,1].visible = False
bd[3,2].visible = False
bd[4,0].visible = False
bd[4,2].visible = False

bd[1,0].when_pressed = up
bd[1,2].when_pressed = down
bd[0,1].when_pressed = left
bd[2,1].when_pressed = right

bd[4,1].color = "red"
bd[4,1].when_pressed = lampara

bd.when_released=stop

# Bot de telegram
@bot.message_handler(commands=['start', 'iniciar'])
def iniciar_telegram(message):
	# Obtener el chat_id del mensaje
	global chat_id
	chat_id = message.chat.id
	bot.reply_to(message,"Hola! tu ID es: {} \nlos comandos para utilizar el bot son:\n/foto".format(chat_id))
    
@bot.message_handler(commands=['foto', 'photo'])
def enviar_foto(message):
	# Crea una instancia de la cámara
	camera = picamera.PiCamera()

	foto_path = '/home/robot/Imágenes/foto.jpg'
	camera.capture(foto_path) # Se guarda la foto
	
	with open(foto_path, 'rb') as foto:
		bot.send_photo(message.chat.id, foto)
	
	camera.close()

@bot.message_handler(commands=['emocion'])
def iniciar_emocion(message):
	emocion()
	
@bot.message_handler(commands=['baila'])
def iniciar_baile(message):
	baile()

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

# Movimiento predefinidos
def emocion():
	for i in range(4):
		robot.left()
		time.sleep(0.1)
		robot.right()
		time.sleep(0.1)
	robot.stop()

def baile():
	for i in range(12):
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
	
bot.polling()

pause()
