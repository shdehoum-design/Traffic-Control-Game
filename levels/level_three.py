import pygame
from settings import *
from .base import LevelBase


class LevelThree(LevelBase):
    """Level 3: one-lane bridge control."""

    def toggle_bridge_direction(self):
        """
        Level 3 core rule:
        The vertical bridge is one-lane, so only one direction can pass at a time.
        SPACE switches between top-to-bottom and bottom-to-top traffic.
        """
        self.bridge_direction = "up" if self.bridge_direction == "down" else "down"

    def is_bridge_car_blocked(self, current_car):
        """Level 3 Bridge Control waiting logic.

        Fix for Level 3:
        Cars that are waiting for the bridge now form a clean queue before
        the stop line instead of stopping on top of each other.

        Rules:
        - Only one bridge direction is open at a time.
        - Cars from the closed direction wait before the stop line.
        - Waiting cars get different queue positions.
        - A new direction cannot enter while the opposite direction is still
          inside the bridge zone.
        """
        center_x = WIDTH // 2
        center_y = HEIGHT // 2

        bridge_zone = pygame.Rect(center_x - 85, center_y - 150, 170, 300)

        top_stop_line_y = center_y - 200      # stop line for cars coming from top
        bottom_stop_line_y = center_y + 168   # stop line for cars coming from bottom

        queue_spacing = 82
        moving_safe_gap = 74

        car_dir = getattr(current_car, "original_direction", current_car.direction)
        allowed = self.bridge_direction == car_dir

        def is_same_waiting_direction(car):
            return getattr(car, "original_direction", car.direction) == car_dir

        def has_crossed_bridge_stop_line(car):
            other_dir = getattr(car, "original_direction", car.direction)
            if other_dir == "down":
                return car.rect.bottom >= top_stop_line_y + 8
            return car.rect.top <= bottom_stop_line_y - 8

        # Keep moving cars from the same direction from touching each other.
        # This also protects cars after the bridge direction becomes open.
        for other_car in self.cars:
            if other_car == current_car:
                continue

            other_dir = getattr(other_car, "original_direction", other_car.direction)
            if other_dir != car_dir:
                continue

            same_lane = abs(other_car.rect.centerx - current_car.rect.centerx) < 80

            if car_dir == "down":
                in_front = other_car.rect.centery > current_car.rect.centery
                gap = other_car.rect.top - current_car.rect.bottom
            else:
                in_front = other_car.rect.centery < current_car.rect.centery
                gap = current_car.rect.top - other_car.rect.bottom

            if same_lane and in_front and gap < moving_safe_gap:
                return True

        # If the bridge is closed for this car, give it a personal queue slot.
        # The first car waits at the stop line, the second waits behind it, etc.
        if not allowed and not has_crossed_bridge_stop_line(current_car):
            waiting_cars = [
                car for car in self.cars
                if is_same_waiting_direction(car)
                and not has_crossed_bridge_stop_line(car)
            ]

            if car_dir == "down":
                # Cars closer to the bridge have a bigger front y value.
                waiting_cars.sort(key=lambda car: car.rect.bottom, reverse=True)
                queue_index = waiting_cars.index(current_car)
                target_front_y = top_stop_line_y - (queue_index * queue_spacing)

                if current_car.rect.bottom >= target_front_y:
                    return True

            else:  # up
                # Cars closer to the bridge have a smaller front y value.
                waiting_cars.sort(key=lambda car: car.rect.top)
                queue_index = waiting_cars.index(current_car)
                target_front_y = bottom_stop_line_y + (queue_index * queue_spacing)

                if current_car.rect.top <= target_front_y:
                    return True

            return False

        # If the direction is open, a car can approach the bridge only when
        # no opposite-direction car is still inside the bridge zone.
        before_bridge_entry = (
            current_car.rect.bottom < top_stop_line_y
            if car_dir == "down"
            else current_car.rect.top > bottom_stop_line_y
        )

        if allowed and before_bridge_entry:
            for other_car in self.cars:
                if other_car == current_car:
                    continue

                other_dir = getattr(other_car, "original_direction", other_car.direction)
                if other_dir == car_dir:
                    continue

                if other_car.rect.colliderect(bridge_zone):
                    return True

        if allowed and not before_bridge_entry:
            current_car.crossed_stop_line = True

        return False

    def update_bridge_car(self, car):
        """Straight bridge movement with approach lanes and one shared bridge lane."""
        center_x = WIDTH // 2
        center_y = HEIGHT // 2
        old_pos = car.rect.center

        bridge_lane_x = center_x - 35

        if car.original_direction == "down":
            # Keep top-to-bottom cars on the left side while waiting/approaching.
            # They merge into the shared bridge lane only after crossing the stop line.
            approach_lane_x = center_x - 95
            car.direction = "down"
            car.angle = 90

            # Use the approach lane before the bridge, then the shared lane on/after bridge.
            target_x = bridge_lane_x if car.rect.bottom >= center_y - 145 else approach_lane_x
            if abs(car.rect.x - target_x) > 1:
                car.rect.x += 1 if car.rect.x < target_x else -1

            car.rect.y += car.speed

        else:  # up
            approach_lane_x = center_x + 45
            car.direction = "up"
            car.angle = 270

            # Use the approach lane before the bridge, then the shared lane on/after bridge.
            target_x = bridge_lane_x if car.rect.top <= center_y + 170 else approach_lane_x
            if abs(car.rect.x - target_x) > 1:
                car.rect.x += 1 if car.rect.x < target_x else -1

            car.rect.y -= car.speed

        car.x, car.y = car.rect.center
        car.is_moving = car.rect.center != old_pos

        if car.is_moving:
            car.wheel_angle = (car.wheel_angle + 18) % 360

    def check_level_three_collisions(self):
        center_x = WIDTH // 2
        center_y = HEIGHT // 2
        bridge_zone = pygame.Rect(center_x - 85, center_y - 150, 170, 300)

        cars_in_zone = [car for car in self.cars if car.rect.colliderect(bridge_zone)]

        for i in range(len(cars_in_zone)):
            for j in range(i + 1, len(cars_in_zone)):
                car1 = cars_in_zone[i]
                car2 = cars_in_zone[j]

                if getattr(car1, "original_direction", None) == getattr(car2, "original_direction", None):
                    continue

                if car1.rect.inflate(-18, -18).colliderect(car2.rect.inflate(-18, -18)):
                    self.start_crash(car1, car2)
                    return

    def draw_level_three_map(self):
        """Draws Level 3 as a simple vertical one-lane bridge."""
        self.screen.fill((100, 170, 125))

        center_x = WIDTH // 2
        center_y = HEIGHT // 2

        road_color = (82, 86, 92)
        road_edge = (55, 60, 65)
        bridge_color = (95, 100, 105)
        water_color = (70, 145, 190)
        line_color = (245, 220, 90)
        white = (235, 235, 235)

        road_width = 180
        bridge_width = 150

        # River crossing the screen horizontally.
        pygame.draw.rect(self.screen, water_color, (0, center_y - 120, WIDTH, 240))
        pygame.draw.line(self.screen, (50, 115, 160), (0, center_y - 120), (WIDTH, center_y - 120), 5)
        pygame.draw.line(self.screen, (50, 115, 160), (0, center_y + 120), (WIDTH, center_y + 120), 5)

        # Vertical road.
        pygame.draw.rect(self.screen, road_color, (center_x - road_width // 2, 0, road_width, HEIGHT))

        # One-lane bridge section.
        pygame.draw.rect(self.screen, bridge_color, (center_x - bridge_width // 2, center_y - 145, bridge_width, 290), border_radius=12)
        pygame.draw.rect(self.screen, road_edge, (center_x - bridge_width // 2, center_y - 145, bridge_width, 290), 5, border_radius=12)

        # Road edges.
        pygame.draw.line(self.screen, road_edge, (center_x - road_width // 2, 0), (center_x - road_width // 2, HEIGHT), 4)
        pygame.draw.line(self.screen, road_edge, (center_x + road_width // 2, 0), (center_x + road_width // 2, HEIGHT), 4)

        # Center lane marks outside bridge.
        for y in range(20, center_y - 170, 90):
            pygame.draw.rect(self.screen, line_color, (center_x - 4, y, 8, 45), border_radius=3)

        for y in range(center_y + 160, HEIGHT - 20, 90):
            pygame.draw.rect(self.screen, line_color, (center_x - 4, y, 8, 45), border_radius=3)

        # Stop lines.
        pygame.draw.rect(self.screen, white, (center_x - 80, center_y - 200, 160, 7), border_radius=2)
        pygame.draw.rect(self.screen, white, (center_x - 80, center_y + 168, 160, 7), border_radius=2)

        # Subtle approach-lane guides: cars wait on approach lanes, then merge into the bridge lane.
        pygame.draw.line(self.screen, (210, 210, 210), (center_x - 65, 0), (center_x - 65, center_y - 180), 3)
        pygame.draw.line(self.screen, (210, 210, 210), (center_x + 65, center_y + 180), (center_x + 65, HEIGHT), 3)

        # Bridge side barriers.
        pygame.draw.rect(self.screen, (180, 180, 180), (center_x - bridge_width // 2 - 12, center_y - 145, 10, 290), border_radius=4)
        pygame.draw.rect(self.screen, (180, 180, 180), (center_x + bridge_width // 2 + 2, center_y - 145, 10, 290), border_radius=4)

        # Direction arrows on bridge.
        arrow_color = (245, 245, 245)
        if self.bridge_direction == "down":
            pygame.draw.line(self.screen, arrow_color, (center_x, center_y - 70), (center_x, center_y + 50), 6)
            pygame.draw.polygon(self.screen, arrow_color, [(center_x, center_y + 80), (center_x - 15, center_y + 50), (center_x + 15, center_y + 50)])
        else:
            pygame.draw.line(self.screen, arrow_color, (center_x, center_y + 70), (center_x, center_y - 50), 6)
            pygame.draw.polygon(self.screen, arrow_color, [(center_x, center_y - 80), (center_x - 15, center_y - 50), (center_x + 15, center_y - 50)])

        # Direction indicators.
        self.draw_bridge_direction_sign(center_x - 130, center_y - 185, "DOWN", self.bridge_direction == "down")
        self.draw_bridge_direction_sign(center_x + 130, center_y + 185, "UP", self.bridge_direction == "up")

        # Simple decorations.
        self.draw_tree(120, 110)
        self.draw_tree(WIDTH - 130, 110)
        self.draw_tree(120, HEIGHT - 110)
        self.draw_tree(WIDTH - 130, HEIGHT - 110)

    def draw_bridge_direction_sign(self, x, y, label, is_open):
        color = (70, 200, 95) if is_open else (220, 70, 70)
        pygame.draw.rect(self.screen, (255, 255, 255), (x - 48, y - 18, 96, 36), border_radius=10)
        pygame.draw.rect(self.screen, color, (x - 48, y - 18, 96, 36), 3, border_radius=10)

        font = pygame.font.SysFont("arial", 17, bold=True)
        text = font.render(("OPEN " if is_open else "STOP ") + label, True, color)
        self.screen.blit(text, text.get_rect(center=(x, y)))

    def draw_t_junction_lights(self, center_x, center_y):
        """Compatibility: draws simple bridge direction lights for Level 3."""
        down_open = self.bridge_direction == "down"
        up_open = self.bridge_direction == "up"

        self.draw_single_light(center_x + 95, center_y - 210, down_open, False)
        self.draw_single_light(center_x - 140, center_y + 110, up_open, False)

    def draw_t_sign(self, x, y):
        pygame.draw.circle(self.screen, (45, 110, 190), (x, y), 22)
        pygame.draw.circle(self.screen, (245, 245, 245), (x, y), 22, 3)
        font = pygame.font.SysFont("arial", 22, bold=True)
        label = font.render("T", True, (245, 245, 245))
        self.screen.blit(label, label.get_rect(center=(x, y)))

    def draw_single_light(self, x, y, is_green, is_yellow):
        pygame.draw.rect(self.screen, (35, 35, 35), (x, y, 45, 105), border_radius=12)

        red_color = (230, 60, 60) if not is_green and not is_yellow else (90, 40, 40)
        yellow_color = (240, 200, 60) if is_yellow else (90, 80, 35)
        green_color = (60, 200, 90) if is_green else (35, 90, 45)

        pygame.draw.circle(self.screen, red_color, (x + 22, y + 25), 10)
        pygame.draw.circle(self.screen, yellow_color, (x + 22, y + 52), 10)
        pygame.draw.circle(self.screen, green_color, (x + 22, y + 79), 10)

    def draw_tree(self, x, y):
        pygame.draw.rect(self.screen, (95, 60, 30), (x - 5, y + 12, 10, 22))
        pygame.draw.circle(self.screen, (55, 140, 75), (x, y), 22)
        pygame.draw.circle(self.screen, (80, 170, 90), (x - 9, y - 7), 12)
        pygame.draw.circle(self.screen, (80, 170, 90), (x + 9, y - 6), 12)