import os
import time
import pygame
import json
import RPi.GPIO as GPIO

dir = "/home/pi/Final/"

songs = {0: "Roxanne", 1: "Thunderstruck", 2: "BasketCase", 3: "TeenSpirit", 4: "BohemianRhapsody"}
song = 0

parts = ["vocals", "drums", "bass", "other"]

UP_PIN = 27
DOWN_PIN = 23
PAUSE_PIN = 22
QUIT_PIN = 17

WHITE = (255, 255, 255)
BLUE = (255, 255, 0)

pause = False
start = False #pause pin is also used to start, use this to know which mode for buttons with different selection and playback actions
run = True
karaoke = False

started_time = 0
paused_time = 0

GPIO.setmode(GPIO.BCM)
GPIO.setup(UP_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(DOWN_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(PAUSE_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(QUIT_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

pygame.init()
pygame.mixer.init()
pygame.mixer.set_num_channels(4)

lcd = pygame.display.set_mode((320, 240))
lcd.fill((0, 0, 0))
clock = pygame.time.Clock()
font = pygame.font.Font(None, 30)

def on_up(channel):
    global start, song, karaoke, parts

    print("song: " + songs.get(song))
    
    if not start: #currently in selection
        if song > 0:
            song -= 1
        print("song: " + songs.get(song))

    else:
        if karaoke: #need to set to not karaoke
            parts.append("vocals")
            channel["vocals"].play(sounds[p])
            karaoke = False
        else: #need to set to karaoke
            channel["vocals"].stop()
            parts.remove("vocals")
            karaoke = True

def on_down(channel):

    global start, song, karaoke, parts, pause
    
    print("song: " + songs.get(song))

    if not start:
        if song < 4:
            song += 1
        print("song: " + songs.get(song))

    else:
        if karaoke:
            karaoke = False
            parts.append("vocals")
        for p in parts:
            channels[p].stop()
        pause = False
        start = False


def on_pause(channel):
    global start, pause, started_time, paused_time

    if not start: #we are starting the song
        for p in parts:
            channels[p].play(sounds[p])
        started_time = pygame.time.get_ticks()
        paused_time = 0
        start = True
        pause = False
        print("starting song: " + songs.get(song))

    if pause: #if currently paused
        pygame.mixer.unpause()
        started_time += pygame.time.get_ticks() - paused_time
        pause = False
    else:
        pygame.mixer.pause()
        paused_time = pygame.time.get_ticks()
        pause = True
        
def on_quit(channel):
    global run
    print("quit pressed")
    run = False

GPIO.add_event_detect(UP_PIN, GPIO.FALLING, callback=on_up, bouncetime=300)
GPIO.add_event_detect(DOWN_PIN, GPIO.FALLING, callback=on_down, bouncetime=300)
GPIO.add_event_detect(PAUSE_PIN, GPIO.FALLING, callback=on_pause, bouncetime=300)
GPIO.add_event_detect(QUIT_PIN, GPIO.FALLING, callback=on_quit, bouncetime=300)

with open(dir + songs.get(song) + "/lyrics.json") as f:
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
	sounds[p] = pygame.mixer.Sound(dir + songs.get(song) + "/" + songs.get(song) + "_" + p + ".wav")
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
