import io
import socket
import struct
import time
import picamera

# Configuración del servidor de transmisión
HOST = '0.0.0.0'  # Dirección IP del servidor (0.0.0.0 para cualquier interfaz)
PORT = 8000      # Puerto de comunicación

# Inicializar la cámara
camera = picamera.PiCamera()
camera.resolution = (640, 480)

# Iniciar la transmisión de imágenes
server_socket = socket.socket()
server_socket.bind((HOST, PORT))
server_socket.listen(0)

print("Esperando conexión...")

connection = server_socket.accept()[0].makefile('wb')
try:
    while True:
        # Capturar una imagen y transmitirla
        stream = io.BytesIO()
        camera.capture(stream, format='jpeg', use_video_port=True)
        stream.seek(0)
        image = stream.read()

        # Enviar el tamaño de la imagen
        connection.write(struct.pack('<L', len(image)))
        connection.flush()

        # Enviar la imagen en paquetes de 1024 bytes
        connection.write(image)
        connection.flush()

finally:
    connection.close()
    server_socket.close()