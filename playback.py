import os
import time
import pygame
import RPi.GPIO as GPIO

dir = "/home/pi/Final/"

song = "Roxanne"

parts = ["vocals", "drums", "bass", "other"]

START_PIN = 22
PAUSE_PIN = 17

pygame.mixer.init()
pygame.mixer.set_num_channels(4)

sounds = {}
channels = {}

for i, p in enumerate(parts):
	sounds[p] = pygame.mixer.Sound(dir + song + "/" + song + "_" + p + ".wav")
	channels[p] = pygame.mixer.Channel(i)

start = False
pause = False

def on_start(channel):
	global start, pause
	if not start:
		for p in parts:
			channels[p].play(sounds[p])
		start = True
		pause = False
	else:
		for p in parts:
			channels[p].stop()
		start = False
		pause = False 

def on_pause(channel):
	global start, pause

	if not start:
		return 

	if pause:
		pygame.mixer.unpause()
		pause = False
	else:
		pygame.mixer.pause()
		pause = True

GPIO.setmode(GPIO.BCM)

GPIO.setup(START_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(PAUSE_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

GPIO.add_event_detect(START_PIN, GPIO.FALLING, callback=on_start, bouncetime=300)
GPIO.add_event_detect(PAUSE_PIN, GPIO.FALLING, callback=on_pause, bouncetime=300)

try:
	while True:
		if start and not pause:
			if not any(c.get_busy() for c in channels.values()):
				start = False
				# done
		time.sleep(0.1)
finally:
	pygame.mixer.quit()
	GPIO.cleanup()