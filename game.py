import pygame
import sys
import random

try:
    import pymunk
except ImportError:
    pymunk = None

from settings import *
from managers.stage_manager import StageManager
from managers.sound_manager import SoundManager
from managers.ui_manager import UIManager
from traffic_light import TrafficLight
from car import Car
from levels.level_one import LevelOne
from levels.level_two import LevelTwo
from levels.level_three import LevelThree


class Game:
    """Main controller. It delegates level logic to separate OOP classes."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Traffic Hero")
        self.clock = pygame.time.Clock()

        self.state = "start"
        self.stage_manager = StageManager()
        self.sound_manager = SoundManager()
        self.traffic_light = TrafficLight()

        self.level_one = LevelOne(self)
        self.level_two = LevelTwo(self)
        self.level_three = LevelThree(self)
        self.ui = UIManager(self)

        self.physics_enabled = pymunk is not None
        self.space = None
        self.physics_crash_detected = False

        self.cars = []
        self.spawn_timer = 0
        self.spawn_order = ["right", "down", "left", "up"]
        self.spawn_index = 0
        self.roundabout_gates = {"left": True, "right": False, "top": False, "bottom": True}
        self.bridge_direction = "down"

        self.background = pygame.image.load("assets/images/background.png").convert()
        self.background = pygame.transform.scale(self.background, (WIDTH, HEIGHT))

        self.title_font = pygame.font.SysFont("arial", 70, bold=True)
        self.subtitle_font = pygame.font.SysFont("arial", 28)
        self.button_font = pygame.font.SysFont("arial", 32, bold=True)
        self.small_font = pygame.font.SysFont("arial", 24)
        self.rule_font = pygame.font.SysFont("arial", 25, bold=True)

        self.start_button = pygame.Rect(0, 0, 320, 62)
        self.how_button = pygame.Rect(0, 0, 320, 62)
        self.exit_button = pygame.Rect(0, 0, 320, 62)
        self.back_button = pygame.Rect(0, 0, 200, 52)
        self.continue_button = pygame.Rect(0, 0, 300, 60)
        self.restart_button = pygame.Rect(0, 0, 60, 60)
        self.start_button.center = (WIDTH // 2, 285)
        self.how_button.center = (WIDTH // 2, 370)
        self.exit_button.center = (WIDTH // 2, 455)
        self.back_button.center = (WIDTH // 2, 555)

        self.title_scale = 1.0
        self.scale_direction = 1
        self.menu_light_timer = 0
        self.menu_light_color = "green"

        self.level = 1
        self.stage = 1
        self.max_level = 3
        self.max_stage = 3
        self.score = 0
        self.cars_passed = 0
        self.game_over_reason = "A crash happened!"
        self.stage_time_limit = 0
        self.stage_timer = 0
        self.time_bonus = 0
        self.crash_timer = 0
        self.crash_flash_timer = 0
        self.crash_cars = []
        self.setup_stage()
        self.stage_timer = self.stage_time_limit * FPS

    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            pygame.display.update()
            self.clock.tick(FPS)

    def handle_events(self):
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit_game()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.state == "start":
                    if self.start_button.collidepoint(mouse_pos):
                        self.reset_game(); self.state = "playing"
                    elif self.how_button.collidepoint(mouse_pos):
                        self.state = "how"
                    elif self.exit_button.collidepoint(mouse_pos):
                        self.quit_game()
                elif self.state == "how" and self.back_button.collidepoint(mouse_pos):
                    self.state = "start"
                elif self.state == "stage_win" and self.continue_button.collidepoint(mouse_pos):
                    if self.stage < self.max_stage:
                        self.go_to_next_stage(); self.state = "playing"
                    elif self.level < self.max_level:
                        self.go_to_next_level(); self.state = "playing"
                    else:
                        self.reset_game(); self.state = "start"
                elif self.state == "game_over" and self.restart_button.collidepoint(mouse_pos):
                    self.reset_game(); self.state = "start"
            if event.type == pygame.KEYDOWN:
                if self.state == "how" and event.key == pygame.K_ESCAPE:
                    self.state = "start"
                elif self.state == "playing":
                    if self.level == 1 and event.key == pygame.K_SPACE:
                        self.traffic_light.switch()
                    elif self.level == 3 and event.key == pygame.K_SPACE:
                        self.level_three.toggle_bridge_direction()
                    elif self.level == 2:
                        if event.key == pygame.K_a: self.level_two.toggle_roundabout_gate("left")
                        elif event.key == pygame.K_d: self.level_two.toggle_roundabout_gate("right")
                        elif event.key == pygame.K_w: self.level_two.toggle_roundabout_gate("top")
                        elif event.key == pygame.K_s: self.level_two.toggle_roundabout_gate("bottom")

    def update(self):
        if self.state in ["start", "how"]:
            self.ui.animate_title(); self.ui.update_menu_light()
        if self.state == "crash_animation":
            self.crash_timer -= 1
            if self.crash_flash_timer > 0: self.crash_flash_timer -= 1
            if self.crash_timer <= 0: self.state = "game_over"
        if self.state == "playing":
            self.stage_timer -= 1
            if self.stage_timer <= 0:
                self.stage_timer = 0
                self.game_over_reason = "Time is up!"
                self.sound_manager.play_lose()
                self.state = "game_over"
                return
            if self.level == 1: self.traffic_light.update()
            self.spawn_timer += 1
            if self.spawn_timer >= self.spawn_rate:
                self.spawn_car(); self.spawn_timer = 0
            for car in self.cars:
                if self.level == 2:
                    if not self.level_two.is_roundabout_car_blocked(car): car.update(self.traffic_light, self.level)
                    else: self.stop_car_motion(car)
                elif self.level == 3:
                    if not self.level_three.is_bridge_car_blocked(car): self.level_three.update_bridge_car(car)
                else:
                    if not self.level_one.is_car_blocked(car): car.update(self.traffic_light, self.level)
            self.step_physics(); self.check_passed_cars(); self.check_collisions()
            if self.state == "playing" and self.cars_passed >= self.target_cars:
                remaining_seconds = max(0, self.stage_timer // FPS)
                self.time_bonus = remaining_seconds * 2
                self.score += self.time_bonus
                self.sound_manager.play_win()
                self.state = "stage_win"

    def draw(self):
        if self.state == "start": self.ui.draw_start()
        elif self.state == "how": self.ui.draw_how_to_play()
        elif self.state == "playing": self.ui.draw_playing()
        elif self.state == "crash_animation": self.ui.draw_crash_animation()
        elif self.state == "game_over": self.ui.draw_game_over()
        elif self.state == "stage_win": self.ui.draw_stage_win()

    def setup_stage(self):
        config = self.stage_manager.get_stage_config(self.level, self.stage)
        self.target_cars = config["target_cars"]
        self.spawn_rate = config["spawn_rate"]
        self.car_speed = config["car_speed"]
        self.stage_time_limit = config["stage_time_limit"]
        self.spawn_order = config["spawn_order"]

    def reset_game(self):
        self.level = 1; self.stage = 1; self.score = 0; self.cars_passed = 0; self.reset_stage()

    def reset_stage(self):
        self.setup_stage(); self.stage_timer = self.stage_time_limit * FPS
        self.game_over_reason = "A crash happened!"; self.time_bonus = 0
        self.cars = []; self.spawn_timer = 0; self.spawn_index = 0
        if self.level == 2: self.level_two.set_default_roundabout_gates()
        else: self.roundabout_gates = {"left": False, "right": False, "top": False, "bottom": False}
        if self.level == 3: self.bridge_direction = "down"
        self.traffic_light = TrafficLight(); self.cars_passed = 0; self.setup_physics_space()
        self.crash_timer = 0; self.crash_flash_timer = 0; self.crash_cars = []
        self.sound_manager.reset_crash_sound()

    def go_to_next_stage(self):
        self.stage += 1; self.reset_stage()

    def go_to_next_level(self):
        self.level += 1; self.stage = 1; self.reset_stage()

    def setup_physics_space(self):
        if not self.physics_enabled or self.level != 2:
            self.space = None; return
        self.space = pymunk.Space(); self.space.gravity = (0, 0); self.space.damping = 0.78
        self.physics_crash_detected = False

    def stop_car_motion(self, car):
        if getattr(car, "use_physics", False) and car.body is not None:
            car.body.velocity = (0, 0); car.body.angular_velocity = 0; car.sync_from_physics()

    def step_physics(self):
        if self.level != 2 or self.space is None: return
        self.space.step(1 / FPS)
        for car in self.cars:
            if getattr(car, "use_physics", False): car.sync_from_physics()

    def remove_car_from_physics(self, car):
        if self.space is not None and hasattr(car, "remove_physics"): car.remove_physics(self.space)

    def is_spawn_area_busy(self, direction):
        for car in self.cars:
            if getattr(car, "original_direction", None) != direction: continue
            if direction == "right" and car.rect.left < 120: return True
            if direction == "left" and car.rect.right > WIDTH - 120: return True
            if direction == "down" and car.rect.top < 120: return True
            if direction == "up" and car.rect.bottom > HEIGHT - 120: return True
        return False

    def spawn_car(self):
        center_x = WIDTH // 2; center_y = HEIGHT // 2
        direction = self.spawn_order[self.spawn_index]
        self.spawn_index = (self.spawn_index + 1) % len(self.spawn_order)
        if self.level in [2, 3] and self.is_spawn_area_busy(direction): return
        colors = [(220, 70, 70), (70, 140, 220), (80, 180, 100), (245, 185, 60),
                  (180, 90, 210), (245, 120, 75), (80, 200, 190), (235, 95, 140)]
        color = random.choice(colors); speed = self.car_speed
        if self.level == 1:
            if direction == "right": x, y = -80, center_y + 35
            elif direction == "left": x, y = WIDTH + 80, center_y - 65
            elif direction == "down": x, y = center_x - 65, -80
            else: x, y = center_x + 35, HEIGHT + 80
        elif self.level == 2:
            if direction == "right": x, y = -100, center_y + 55
            elif direction == "left": x, y = WIDTH + 100, center_y - 55
            elif direction == "down": x, y = center_x - 55, -100
            else: x, y = center_x + 55, HEIGHT + 100
        else:
            if direction == "down": x, y = center_x - 95, -90
            else: x, y = center_x + 45, HEIGHT + 90
        car = Car(x, y, direction, speed, color)
        if self.level == 2 and self.space is not None and hasattr(car, "enable_physics"):
            car.enable_physics(self.space)
        if self.level == 3: car.crossed_stop_line = False
        self.cars.append(car)

    def check_passed_cars(self):
        remaining_cars = []
        for car in self.cars:
            passed = False
            if self.level in [2, 3]:
                if car.is_outside_screen(): passed = True
            else:
                if car.direction == "right" and car.rect.left > WIDTH: passed = True
                elif car.direction == "left" and car.rect.right < 0: passed = True
                elif car.direction == "down" and car.rect.top > HEIGHT: passed = True
                elif car.direction == "up" and car.rect.bottom < 0: passed = True
            if passed:
                self.remove_car_from_physics(car); self.cars_passed += 1; self.score += 10
            else: remaining_cars.append(car)
        self.cars = remaining_cars

    def check_collisions(self):
        if self.level == 1: self.level_one.check_level_one_collisions()
        elif self.level == 2: self.level_two.check_level_two_collisions()
        else: self.level_three.check_level_three_collisions()

    def start_crash(self, car1, car2):
        self.game_over_reason = "A crash happened!"
        self.crash_cars = [car1, car2]
        self.sound_manager.play_lose()
        self.crash_timer = 45
        self.crash_flash_timer = 18
        self.state = "crash_animation"
        self.sound_manager.play_crash()

    def quit_game(self):
        pygame.quit(); sys.exit()
