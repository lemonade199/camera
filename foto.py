#!/usr/bin/env python3
# -- coding: utf-8 --

import cv2
import numpy as np
import sys
import time

# ================================
# CONFIGURATION
# ================================
IMG_PATH = "asset/dv.jpg"        # Image file path
TERMINAL_WIDTH = 100            # Increase for higher detail (try 120–200)
PRINT_DURATION = 5.0            # Total animation time in seconds

# Rich ASCII gradient from dark → light
ASCII_CHARS = ' .:^"\';Il!i><~+_-?][}{1)(|\\tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$'

# ================================
# LOAD & PREPROCESS IMAGE
# ================================
img = cv2.imread(IMG_PATH)
if img is None:
    print("Error: cannot load image:", IMG_PATH)
    sys.exit(1)

h, w, _ = img.shape
aspect_ratio = h / w
new_height = int(aspect_ratio * TERMINAL_WIDTH * 0.65)  # more vertical accuracy
img = cv2.resize(img, (TERMINAL_WIDTH, new_height))

# Convert to RGB & Grayscale
img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)

# Optional contrast enhancement (makes details pop)
gray = cv2.convertScaleAbs(gray, alpha=1.2, beta=0)

# ================================
# BUILD ASCII IMAGE
# ================================
output_lines = []
for y in range(new_height):
    line = []
    for x in range(TERMINAL_WIDTH):
        brightness = gray[y, x]
        r, g, b = img[y, x]
        char_index = int(brightness / 255 * (len(ASCII_CHARS) - 1))
        char = ASCII_CHARS[char_index]
        line.append(f"\x1b[38;2;{r};{g};{b}m{char}\x1b[0m")
    output_lines.append("".join(line))

# ================================
# PRINT PROGRESSIVELY (~5s)
# ================================
total_lines = len(output_lines)
delay_per_line = PRINT_DURATION / total_lines

for line in output_lines:
    print(line)
    time.sleep(delay_per_line)