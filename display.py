import pygame
import json
import RPi.GPIO as GPIO

WHITE = (255, 255, 255)
BLUE = (255, 255, 0)

code_run = True

def GPIO27_callback(channel):
    global code_run
    code_run = False

GPIO.setup(27, GPIO.IN, pull_up_down = GPIO.PUD_UP)
GPIO.add_event_detect(27, GPIO.FALLING, callback=GPIO27_callback)

pygame.init()

lcd = pygame.display.set_mode((320, 240))
lcd.fill((0, 0, 0))
clock = pygame.time.Clock()
font = pygame.font.Font(None, 30)

with open('home/pi/Final/Roxanne/lyrics.json') as f:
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

        done_lines.append({"start": line["start"], "end": line["end"], "words": words_data})

    return done_lines

lines = make_lines(lyrics, font, 320, 105)

start_ticks = pygame.time.get_ticks()

while code_run:

    current_time = (pygame.time.get_ticks() - start_ticks)

    lcd.fill((0, 0, 0))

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

    pygame.display.flip()
    clock.tick(60)
