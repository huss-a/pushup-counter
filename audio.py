import pygame
import threading

pygame.mixer.init()


def load_sound(file_path):
    return pygame.mixer.Sound(file_path)


def play_sound(sound):
    threading.Thread(target=lambda: sound.play()).start()
