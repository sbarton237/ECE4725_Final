import os
import time
import pygame
import json
import RPi.GPIO as GPIO

dir = "/home/pi/Final/"

song = "Roxanne"

parts = ["vocals", "drums", "bass", "other"]

START_PIN = 22
PAUSE_PIN = 17
QUIT_PIN = 27

WHITE = (255, 255, 255)
BLUE = (255, 255, 0)

start = False
pause = False

run = True

started_time = 0
paused_time = 0

GPIO.setmode(GPIO.BCM)
GPIO.setup(START_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(PAUSE_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(QUIT_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

pygame.init()
pygame.mixer.init()
pygame.mixer.set_num_channels(4)

lcd = pygame.display.set_mode((320, 240))
lcd.fill((0, 0, 0))
clock = pygame.time.Clock()
font = pygame.font.Font(None, 30)

def on_start(channel):
    global start, pause, started_time, paused_time
    if not start:
        for p in parts:
            channels[p].play(sounds[p])
        started_time = pygame.time.get_ticks()
        paused_time = 0
        start = True
        pause = False
    else:
        for p in parts:
            channels[p].stop()
        start = False
        pause = False 

def on_pause(channel):
    global start, pause, started_time, paused_time

    if not start:
        return 

    if pause:
        pygame.mixer.unpause()
        started_time += pygame.time.get_ticks() - paused_time
        pause = False
    else:
        pygame.mixer.pause()
        paused_time = pygame.time.get_ticks()
        pause = True
        
def on_quit(channel):
    global run
    run = False

GPIO.add_event_detect(START_PIN, GPIO.FALLING, callback=on_start, bouncetime=300)
GPIO.add_event_detect(PAUSE_PIN, GPIO.FALLING, callback=on_pause, bouncetime=300)
GPIO.add_event_detect(QUIT_PIN, GPIO.FALLING, callback=on_quit, bouncetime=300)

with open(dir + song + "/lyrics.json") as f:
    lyrics = json.load(f)

def make_lines(lyrics, font, screen_width, y_pos):
    done_lines = []
    space_width = font.size(" ")[0]

    for line in lyrics:
        words_data = []
        total_line_width = 0

        for w in line["words"]:
            inactive = font.render(w["text"], True, WHITE)
            active = font.render(w["text"], True, BLUE)

            width = inactive.get_width()
            words_data.append({"start": w["start"], "end": w["end"], "inactive": inactive, "active": active, "width": width})
            total_line_width += width + space_width

        total_line_width -= space_width

        current_x = (screen_width - total_line_width) // 2
        for w_data in words_data:
            w_data["pos"] = (current_x, y_pos)
            current_x += w_data["width"] + space_width
        done_lines.append({"start": line["line_start"], "end": line["line_end"], "words": words_data})

    return done_lines

lines = make_lines(lyrics, font, 320, 105)

sounds = {}
channels = {}

for i, p in enumerate(parts):
	sounds[p] = pygame.mixer.Sound(dir + song + "/" + song + "_" + p + ".wav")
	channels[p] = pygame.mixer.Channel(i)

try:
    while run:
        lcd.fill((0, 0, 0))

        if start:
            if not pause:
                current_time = pygame.time.get_ticks() - started_time

            active_line = None
            for line in lines:
                if line["start"] <= current_time <= line["end"]:
                    active_line = line
                    break

            if active_line:
                for word in active_line["words"]:
                    if word["start"] <= current_time <= word["end"]:
                        surface = word["active"]
                    else:
                        surface = word["inactive"]

                    lcd.blit(surface, word["pos"])

            if not pause and not any(c.get_busy() for c in channels.values()):
                start = False
                pause = False

        pygame.display.flip()
        clock.tick(60)
finally:
    pygame.mixer.quit()
    GPIO.cleanup()