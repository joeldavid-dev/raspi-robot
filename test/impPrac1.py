from gpiozero import PWMLED
from gpiozero import Button
from time import sleep

led=PWMLED(18)
pulso=Button(23)

while True:
    if pulso.is_pressed:
        for val in range(0,10):
            led.value = val/10
            sleep(0.03)
        
        for val in range(10,-1, -1):
            led.value = val/10
            sleep(0.03)
