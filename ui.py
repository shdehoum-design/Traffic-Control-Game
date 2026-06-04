import pygame
from settings import *

def draw_text(screen, text, x, y, size=30):
    font = pygame.font.SysFont(None, size)
    img = font.render(text, True, WHITE)
    screen.blit(img, (x, y))