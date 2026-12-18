import io
import socket
import struct
import sys
from PIL import Image
import cv2
import numpy as np

# Configuración del cliente para recibir el video
# Uso: python recepcion.py [IP_DE_LA_RASPBERRY]
HOST = sys.argv[1] if len(sys.argv) > 1 else '192.168.1.68'  # Dirección IP de la Raspberry Pi
PORT = 8000                           # Puerto de comunicación

print('Conectando a {}:{}...'.format(HOST, PORT))

# Crear el socket del cliente
client_socket = socket.socket()
client_socket.connect((HOST, PORT))
connection = client_socket.makefile('rb')

try:
    while True:
        # Recibir el tamaño del fotograma
        image_len = struct.unpack('<L', connection.read(struct.calcsize('<L')))[0]

        # Recibir el fotograma
        image_stream = io.BytesIO()
        image_stream.write(connection.read(image_len))
        image_stream.seek(0)

        # Convertir el fotograma a imagen utilizando Pillow
        image = Image.open(image_stream)

        # Mostrar el fotograma en la computadora utilizando OpenCV
        cv2.imshow('Video', cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR))
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:
    connection.close()
    client_socket.close()
    cv2.destroyAllWindows()
