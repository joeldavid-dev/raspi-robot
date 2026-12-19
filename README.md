# 🤖 Raspi Robot

Robot explorador controlado desde el celular y construido con una **Raspberry Pi**. Sirve para revisar lugares de difícil acceso o peligrosos para una persona, como ductos, espacios bajo el piso, zonas estrechas o derrumbes pequeños. El robot transmite video en vivo a una computadora y evita chocar por su cuenta.

<img width="300" height="169" alt="Raspi Robot miniatura" src="https://github.com/user-attachments/assets/f8d8bc53-887f-40dc-84d5-6bff0f53d3e5" />

---

## ✨ Características

- 📱 **Control remoto por Bluetooth** desde el celular con la app [Blue Dot](https://bluedot.readthedocs.io/).
- 🎥 **Video en vivo** desde la cámara del robot hacia una computadora en la misma red Wi-Fi.
- 🛑 **Evita obstáculos**: un sensor ultrasónico detiene el robot cuando hay algo a menos de 20 cm, y luego retrocede.
- 💡 **Lámpara LED** con encendido gradual para iluminar lugares oscuros.
- 🔊 **Sonidos y movimientos predefinidos** (versión con sonido): una "emoción", un baile y una burla.
- 🔁 **Arranque automático** al encender la Raspberry Pi, sin necesidad de monitor ni teclado.

---

## ⚙️ Cómo funciona

```mermaid
flowchart LR
    Cel["📱 Celular<br/>(app Blue Dot)"] -- Bluetooth --> Pi
    subgraph Robot
        Pi["Raspberry Pi"]
        Pi --> Motores["Driver + motores"]
        Pi --> LED["Lámpara LED"]
        Pi --> Bocina["Bocina"]
        Sensor["Sensor ultrasónico"] --> Pi
        Cam["Cámara"] --> Pi
    end
    Pi -- "Wi-Fi (TCP, puerto 8000)" --> PC["💻 Computadora<br/>(recepcion.py)"]
```

1. **Control:** la app Blue Dot muestra una cuadrícula de botones en el celular. Cada botón llama a una función del robot (avanzar, girar, encender la lámpara, etc.). El robot se detiene al soltar el botón.
2. **Seguridad:** antes de avanzar, el robot mide la distancia con el sensor ultrasónico y la sigue revisando cada 0.05 s mientras avanza. Si detecta un obstáculo, se detiene, hace una "emoción" y retrocede.
3. **Video:** la Raspberry Pi abre un servidor en el puerto `8000` y envía fotogramas JPEG de 640×480. En la computadora, `recepcion.py` se conecta y los muestra en una ventana. Si la computadora se desconecta, el robot espera una nueva conexión.

### Controles en el celular

La app muestra una cuadrícula de 5 × 3 botones:

|            | Columna 0    | Columna 1    | Columna 2    | Columna 3          | Columna 4      |
|------------|:------------:|:------------:|:------------:|:------------------:|:--------------:|
| **Fila 0** |              | ⬆️ Avanzar   |              | 🟢 Emoción          |                |
| **Fila 1** | ⬅️ Izquierda |              | ➡️ Derecha   | 🟠 Burla (sonido)\* | 🔴 Lámpara     |
| **Fila 2** |              | ⬇️ Retroceder |              | 🟢 Baile            |                |

\* El botón naranja solo aparece en `robot-sonido.py`.

---

## 🧰 Hardware necesario

| Componente | Uso | Notas |
|---|---|---|
| Raspberry Pi con Wi-Fi y Bluetooth | Cerebro del robot | Por ejemplo, una Raspberry Pi 3 o 4 |
| Tarjeta microSD | Sistema operativo | Raspberry Pi OS |
| Módulo de cámara para Raspberry Pi | Video en vivo | Se conecta al puerto CSI |
| Chasis con 2 motores DC y ruedas | Movimiento | Tracción diferencial (izquierda/derecha) |
| Driver de motores de puente H doble | Controlar los motores | Por ejemplo, L298N o L293D |
| Sensor ultrasónico HC-SR04 | Detectar obstáculos | ⚠️ Ver la nota sobre ECHO abajo |
| LED de alto brillo + resistencia | Lámpara | Para un LED potente, usa un transistor |
| Bocina con entrada de 3.5 mm o USB | Sonidos | Solo para `robot-sonido.py` |
| Batería o power bank | Alimentación | Se recomienda una fuente aparte para los motores |
| Celular Android | Control remoto | Con la app **Blue Dot** instalada |
| Cables y protoboard | Conexiones | |

> [!WARNING]
> El pin **ECHO** del HC-SR04 entrega 5 V, pero los GPIO de la Raspberry Pi solo aceptan **3.3 V**. Usa un divisor de voltaje (por ejemplo, resistencias de 1 kΩ y 2 kΩ) entre ECHO y el GPIO 4 para no dañar la placa.

### Conexiones (numeración BCM)

| Componente | Pin | GPIO |
|---|---|:---:|
| Motor izquierdo | Adelante / atrás | 15 / 18 |
| Motor derecho | Adelante / atrás | 23 / 24 |
| Lámpara LED | Señal PWM | 14 |
| Sensor ultrasónico | TRIG | 3 |
| Sensor ultrasónico | ECHO (con divisor de voltaje) | 4 |

---

## 📁 Estructura del proyecto

```
raspi-robot/
├── robot.py            # Programa principal (sin sonido)
├── robot-sonido.py     # Programa principal con efectos de sonido
├── transmision.py      # Servidor de video por separado (Raspberry Pi)
├── recepcion.py        # Visor de video (se ejecuta en la computadora)
├── sounds/             # Efectos de sonido .wav
├── test/               # Pruebas de cada componente
│   ├── distancia.py    # Lectura del sensor ultrasónico
│   ├── pruebaAudio.py  # Reproducción de audio
│   ├── pruebaCamara.py # Bot de Telegram que envía una foto con /foto
│   └── impPrac1.py     # Práctica: LED con atenuación y botón
└── Comandos.txt        # Notas de configuración
```

---

## 🚀 Instalación y uso

### 1. En la Raspberry Pi

Habilita la cámara (en las versiones recientes de Raspberry Pi OS, activa la **cámara legacy** desde `sudo raspi-config`, porque el proyecto usa `picamera`) e instala las dependencias:

```bash
sudo apt install python3-picamera python3-pygame
pip3 install bluedot gpiozero RPi.GPIO pyTelegramBotAPI
```

Clona el repositorio en la ruta que esperan los sonidos:

```bash
cd /home/robot/Desktop
git clone <url-del-repositorio> raspi-robot
```

Empareja el celular con la Raspberry Pi por Bluetooth y ejecuta el robot:

```bash
python3 robot-sonido.py   # o robot.py para la versión sin sonido
```

Abre la app **Blue Dot** en el celular y conéctate a la Raspberry Pi.

### 2. En la computadora (para ver el video)

```bash
pip install opencv-python pillow numpy
python recepcion.py 192.168.1.68   # usa la IP de tu Raspberry Pi
```

Presiona `q` para cerrar la ventana de video.

### 3. Arranque automático

Para que el robot se inicie al encender la Raspberry Pi, edita `/etc/rc.local`:

```bash
sudo nano /etc/rc.local
```

y agrega esta línea **antes** de `exit 0`:

```bash
python3 /home/robot/Desktop/raspi-robot/robot-sonido.py &
```

### Bot de Telegram (opcional)

`test/pruebaCamara.py` lee el token del bot desde un archivo `token.txt` en la raíz del proyecto. Ese archivo está en `.gitignore` y nunca debe subirse al repositorio:

```bash
echo "TU_TOKEN_DE_BOTFATHER" > token.txt
```
