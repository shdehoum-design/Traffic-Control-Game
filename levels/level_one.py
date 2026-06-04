import pygame
from settings import *
from .base import LevelBase


class LevelOne(LevelBase):
    """Level 1: classic traffic-light intersection."""

    def is_car_blocked(self, current_car):
        safe_distance = 90

        for other_car in self.cars:
            if other_car == current_car:
                continue
            if other_car.direction != current_car.direction:
                continue

            if current_car.direction == "right":
                same_lane = abs(other_car.rect.y - current_car.rect.y) < 18
                in_front = other_car.rect.x > current_car.rect.x
                too_close = other_car.rect.left - current_car.rect.right < safe_distance

            elif current_car.direction == "left":
                same_lane = abs(other_car.rect.y - current_car.rect.y) < 18
                in_front = other_car.rect.x < current_car.rect.x
                too_close = current_car.rect.left - other_car.rect.right < safe_distance

            elif current_car.direction == "down":
                same_lane = abs(other_car.rect.x - current_car.rect.x) < 18
                in_front = other_car.rect.y > current_car.rect.y
                too_close = other_car.rect.top - current_car.rect.bottom < safe_distance

            elif current_car.direction == "up":
                same_lane = abs(other_car.rect.x - current_car.rect.x) < 18
                in_front = other_car.rect.y < current_car.rect.y
                too_close = current_car.rect.top - other_car.rect.bottom < safe_distance

            else:
                continue

            if same_lane and in_front and too_close:
                return True

        return False

    def check_level_one_collisions(self):
        center_x = WIDTH // 2
        center_y = HEIGHT // 2

        danger_zone = pygame.Rect(center_x - 70, center_y - 70, 140, 140)
        horizontal_cars = []
        vertical_cars = []

        for car in self.cars:
            if car.rect.colliderect(danger_zone):
                if car.direction in ["right", "left"]:
                    horizontal_cars.append(car)
                elif car.direction in ["up", "down"]:
                    vertical_cars.append(car)

        if horizontal_cars and vertical_cars:
            self.start_crash(horizontal_cars[0], vertical_cars[0])

    def draw_level_one_map(self):
        self.screen.fill((115, 190, 115))

        road_color = (85, 90, 95)
        road_edge = (65, 70, 75)
        line_color = (245, 220, 90)

        road_width = 180
        center_x = WIDTH // 2
        center_y = HEIGHT // 2

        pygame.draw.rect(self.screen, road_color, (0, center_y - road_width // 2, WIDTH, road_width))
        pygame.draw.rect(self.screen, road_color, (center_x - road_width // 2, 0, road_width, HEIGHT))

        pygame.draw.line(self.screen, road_edge, (0, center_y - road_width // 2), (WIDTH, center_y - road_width // 2), 4)
        pygame.draw.line(self.screen, road_edge, (0, center_y + road_width // 2), (WIDTH, center_y + road_width // 2), 4)
        pygame.draw.line(self.screen, road_edge, (center_x - road_width // 2, 0), (center_x - road_width // 2, HEIGHT), 4)
        pygame.draw.line(self.screen, road_edge, (center_x + road_width // 2, 0), (center_x + road_width // 2, HEIGHT), 4)

        pygame.draw.rect(self.screen, (75, 80, 85), (center_x - 90, center_y - 90, 180, 180))

        for x in range(0, WIDTH, 90):
            if not (center_x - 120 < x < center_x + 120):
                pygame.draw.rect(self.screen, line_color, (x, center_y - 4, 45, 8), border_radius=3)

        for y in range(0, HEIGHT, 90):
            if not (center_y - 120 < y < center_y + 120):
                pygame.draw.rect(self.screen, line_color, (center_x - 4, y, 8, 45), border_radius=3)

    def draw_game_traffic_lights(self, center_x, center_y):
        horizontal_green = self.traffic_light.state == "horizontal_green"
        vertical_green = self.traffic_light.state == "vertical_green"

        horizontal_yellow = self.traffic_light.state == "horizontal_yellow"
        vertical_yellow = self.traffic_light.state == "vertical_yellow"

        self.draw_single_light(center_x - 150, center_y - 150, horizontal_green, horizontal_yellow)
        self.draw_single_light(center_x + 115, center_y + 100, vertical_green, vertical_yellow)

    def draw_single_light(self, x, y, is_green, is_yellow):
        pygame.draw.rect(self.screen, (35, 35, 35), (x, y, 45, 105), border_radius=12)

        red_color = (230, 60, 60) if not is_green and not is_yellow else (90, 40, 40)
        yellow_color = (240, 200, 60) if is_yellow else (90, 80, 35)
        green_color = (60, 200, 90) if is_green else (35, 90, 45)

        pygame.draw.circle(self.screen, red_color, (x + 22, y + 25), 10)
        pygame.draw.circle(self.screen, yellow_color, (x + 22, y + 52), 10)
        pygame.draw.circle(self.screen, green_color, (x + 22, y + 79), 10)