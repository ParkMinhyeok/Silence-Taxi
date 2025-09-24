import keyboard
import os
import time

# 키와 mp3 파일 매핑
sound_map = {
    "1": "./key1.mp3",
    "2": "./key2.mp3",
    "3": "./key3.mp3"
}

AUDIO_DEVICE = "hw:2,0"

print("Press 1, 2, 3 or SPACE to play sound. Press ESC to exit.")

while True:
    for key, mp3_file in sound_map.items():
        if keyboard.is_pressed(key):
            print(f"Playing: {mp3_file}")
            os.system(f"mpg123 -a {AUDIO_DEVICE} {mp3_file}")
            time.sleep(0.2)
    if keyboard.is_pressed("esc"):
        print("Exiting...")
        break
