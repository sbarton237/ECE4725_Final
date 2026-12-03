import os
import time
import pygame
import json
import RPi.GPIO as GPIO

import matrix

dir = "/home/pi/Final/"

songs = {0: "Roxanne", 1: "Thunderstruck", 2: "BasketCase", 3: "TeenSpirit", 4: "BohemianRhapsody"}
song = 0

parts = ["vocals", "drums", "bass", "other"]

UP_PIN = 2
DOWN_PIN = 3
PAUSE_PIN = 18
QUIT_PIN = 19

WHITE = (255, 255, 255)
BLUE = (255, 255, 0)

pause = False
start = False #pause pin is also used to start, use this to know which mode for buttons with different selection and playback actions
run = True
karaoke = False

song_start_time = 0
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

with open(dir + songs.get(0) + "/lyrics.json") as f:
    lyrics0 = json.load(f)
with open(dir + songs.get(1) + "/lyrics.json") as f:
    lyrics1 = json.load(f)
with open(dir + songs.get(2) + "/lyrics.json") as f:
    lyrics2 = json.load(f)
with open(dir + songs.get(3) + "/lyrics.json") as f:
    lyrics3 = json.load(f)
with open(dir + songs.get(4) + "/lyrics.json") as f:
    lyrics4 = json.load(f)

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
            total_line_width += width

        if total_line_width > screen_width:
            pass

        current_x = 10
        current_y = 80

        for w_data in words_data:
            t = current_x + w_data["width"]
            if t > screen_width - 10:
                current_x = 10
                current_y += 40
            w_data["pos"] = (current_x, current_y)
            current_x += w_data["width"]
        done_lines.append({"start": line["line_start"], "end": line["line_end"], "words": words_data})
		
    return done_lines

lines0 = make_lines(lyrics0, font, 320, 105)
lines1 = make_lines(lyrics1, font, 320, 105)
lines2 = make_lines(lyrics2, font, 320, 105)
lines3 = make_lines(lyrics3, font, 320, 105)
lines4 = make_lines(lyrics4, font, 320, 105)

lines_dict = {0: lines0, 1: lines1, 2: lines2, 3: lines3, 4: lines4}

sounds0 = {}
channels0 = {}

for i, p in enumerate(parts):
	sounds0[p] = pygame.mixer.Sound(dir + songs.get(0) + "/Roxanne" + "_" + p + ".wav")
	channels0[p] = pygame.mixer.Channel(i)

sounds1 = {}
channels1 = {}

for i, p in enumerate(parts):
	sounds1[p] = pygame.mixer.Sound(dir + songs.get(1) + "/Thunderstruck" + "_" + p + ".wav")
	channels1[p] = pygame.mixer.Channel(i)

sounds2 = {}
channels2 = {}

for i, p in enumerate(parts):
	sounds2[p] = pygame.mixer.Sound(dir + songs.get(2) + "/Basket" + "_" + p + ".wav")
	channels2[p] = pygame.mixer.Channel(i)

sounds3 = {}
channels3 = {}

for i, p in enumerate(parts):
	sounds3[p] = pygame.mixer.Sound(dir + songs.get(3) + "/Smells" + "_" + p + ".wav")
	channels3[p] = pygame.mixer.Channel(i)

sounds4 = {}
channels4 = {}

for i, p in enumerate(parts):
	sounds4[p] = pygame.mixer.Sound(dir + songs.get(4) + "/Bohemian" + "_" + p + ".wav")
	channels4[p] = pygame.mixer.Channel(i)

channels = {0: channels0, 1: channels1, 2: channels2, 3: channels3, 4: channels4}
sounds = {0: sounds0, 1: sounds1, 2: sounds2, 3: sounds3, 4: sounds4}

def on_up(channel):
    global start, song, karaoke
    print("27")
    #print("song: " + songs.get(song))
    
    if not start: #currently in selection
        if song == 0:
            song = 4
        else:
            song -= 1	
        #print("song: " + songs.get(song))

    else:
        if karaoke: #need to set to not karaoke
            #parts.append("vocals")
            channels.get(song)["vocals"].set_volume(1.0)
            karaoke = False
        else: #need to set to karaoke
            channels.get(song)["vocals"].set_volume(0.0)
            #parts.remove("vocals")
            karaoke = True

def on_down(channel):

    global start, song, karaoke, pause, song_start_time, paused_time
    print(23)
    #print("song: " + songs.get(song))

    if not start:
        if song == 4:
            song = 0
        else:
             song += 1
        #print("song: " + songs.get(song))
    else:
        if karaoke:
            karaoke = False
            channels.get(song)["vocals"].set_volume(1.0)
            #parts.append("vocals")
        for p in parts:
            channels.get(song)[p].stop()
        pause = False
        start = False
        song_start_time = 0
        paused_time = 0

def on_pause(channel):
    global start, pause, song_start_time, paused_time
    print("22")
    if not start: #we are starting the song
        for p in parts:
            channels.get(song)[p].play(sounds.get(song)[p])
        song_start_time = pygame.time.get_ticks()
        paused_time = 0
        start = True
        pause = False
        print("starting song: " + songs.get(song))
        return

    if pause: #if currently paused
        pygame.mixer.unpause()
        song_start_time += pygame.time.get_ticks() - paused_time
        pause = False
    else:
        pygame.mixer.pause()
        paused_time = pygame.time.get_ticks()
        pause = True
        
def on_quit(channel):
    global run
    print("17")
    print("quit pressed")
    run = False

GPIO.add_event_detect(UP_PIN, GPIO.FALLING, callback=on_up, bouncetime=300)
GPIO.add_event_detect(DOWN_PIN, GPIO.FALLING, callback=on_down, bouncetime=300)
GPIO.add_event_detect(PAUSE_PIN, GPIO.FALLING, callback=on_pause, bouncetime=300)
GPIO.add_event_detect(QUIT_PIN, GPIO.FALLING, callback=on_quit, bouncetime=300)


try:
    while run:
        lcd.fill((0, 0, 0))

        if start:
            if not pause:
                current_time = pygame.time.get_ticks() - song_start_time
            else:
                current_time = paused_time - song_start_time
                
            matrix.draw(sounds.get(song), current_time, karaoke)
            
            lines = lines_dict.get(song)
            active_line = None
            for line in lines:
                if line["start"] <= current_time < line["end"]:
                    active_line = line
                    break

            if active_line:
                for word in active_line["words"]:
                    if word["start"] <= current_time < word["end"]:
                        surface = word["active"]
                    else:
                        surface = word["inactive"]

                    lcd.blit(surface, word["pos"])

            if not pause and not any(c.get_busy() for c in channels.get(song).values()):
                start = False
                pause = False
                song_start_time = 0
                paused_time = 0
        else:
            matrix.clear()
            text = font.render(songs.get(song), True, WHITE)
            rect = text.get_rect(center=(160, 120))
            lcd.blit(text, rect)
        pygame.display.flip()
        clock.tick(60)
finally:
    matrix.clear()
    pygame.mixer.quit()
    GPIO.cleanup()
