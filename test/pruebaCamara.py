import os
import picamera
import telebot

# El token se lee de token.txt en la carpeta raíz del proyecto (ignorado por git)
RUTA_TOKEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'token.txt')

with open(RUTA_TOKEN) as archivo:
	API_TOKEN = archivo.read().strip()

bot=telebot.TeleBot(API_TOKEN)

@bot.message_handler(commands=['foto'])
def fotoPi(message):
	# Crea una instancia de la cámara
	camera = picamera.PiCamera()

	foto_path = '/home/robot/Imágenes/foto.jpg'
	camera.capture(foto_path) # Se guarda la foto


	with open(foto_path, 'rb') as foto:
		bot.send_photo(message.chat.id, foto)

	camera.close()

bot.polling()
