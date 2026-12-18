import pygame
import time

# Inicializar pygame
pygame.init()

# Ruta del archivo de sonido a reproducir
ruta_del_sonido = './sounds/Fiesta-bot.wav'  # Ruta y nombre del archivo de sonido

# Cargar el sonido
sonido = pygame.mixer.Sound(ruta_del_sonido)

# Reproducir el sonido
sonido.play()

# Esperar a que termine la reproducción
while pygame.mixer.get_busy():
    time.sleep(0.1)

# Finalizar pygame
pygame.quit()




