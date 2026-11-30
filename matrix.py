import numpy as np
import pygame 
from rgbmatrix import RGBMatrix, RGBMatrixOptions, graphics 

parts = ["vocals", "drums", "bass", "other"]
colors = {
    "bass": (0, 0, 255),
    "drums": (255, 0, 0),
    "vocals": (160, 0, 255),
    "other": (0, 255, 0),
    "user": (255, 255, 255),
}
freqs = [(0, 200), (200, 400), (400, 600), (600, 800), (800, 1000), (1000, 20000)]

options = RGBMatrixOptions()
options.rows = 32
options.cols = 32
options.hardware_mapping = "adafruit-hat"
options.gpio_slowdown = 4
options.drop_privileges = False 

matrix = RGBMatrix(options=options)
canvas = matrix.CreateFrameCanvas()

samples = 2048

def bars(sound, ms): # bar height @ time 'ms' in song 
    rate = pygame.mixer.get_init()[0]
    start = int(ms * rate / 1000)
    
    chunk = pygame.sndarray.samples(sound)[start:start + samples, 0]
    if len(chunk) < samples:
        return [0, 0, 0, 0, 0, 0]
    
    volume = np.abs(np.fft.rfft(chunk)) / 32768 / (samples / 2) # scale 0.0 to 1.0
    step = rate / samples
    
    heights = []
    for lo, hi in freqs:
        loudest = volume[int(lo / step):int(hi / step)].max()
        db = 20 * np.log10(loudest + 1e-9)
        heights.append(max(0, min(30, int((db + 60) / 2)))) # 2 db/pixel
    
    return heights 

def draw(sounds, ms, karaoke):
    global canvas
    canvas.Clear()
    
    for i, p in enumerate(parts):
        c = graphics.Color(*colors[p])
        for bar, h in enumerate(bars(sounds[p], ms)):
            if h > 0:
                x = i * 8 + bar + 1
                graphics.DrawLine(canvas, x, 31, x, 32 - h, c)
    
    canvas = matrix.SwapOnVSync(canvas)
    
def clear():
    global canvas
    canvas.Clear()
    canvas = matrix.SwapOnVSync(canvas)