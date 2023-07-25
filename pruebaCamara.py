import os
from gpiozero import LED
import picamera
import telebot

API_TOKEN= '5835804700:AAHxIHZQtBILPLvTmaDlnlr1URRXrEuQgkA'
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
