import io
import socket
import struct
from PIL import Image

# Configuración del cliente para recibir la imagen
HOST = '192.168.1.68'  # Dirección IP de la Raspberry Pi
PORT = 8000                           # Puerto de comunicación

# Crear el socket del cliente
client_socket = socket.socket()
client_socket.connect((HOST, PORT))
connection = client_socket.makefile('rb')

try:
    while True:
        # Recibir el tamaño de la imagen
        image_len = struct.unpack('<L', connection.read(struct.calcsize('<L')))[0]

        # Recibir y mostrar la imagen
        image_stream = io.BytesIO()
        image_stream.write(connection.read(image_len))
        image_stream.seek(0)
        image = Image.open(image_stream)
        image.show()

finally:
    connection.close()
    client_socket.close()