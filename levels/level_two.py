import pygame
from settings import *
from .base import LevelBase


class LevelTwo(LevelBase):
    """Level 2: roundabout gate-control challenge."""

    def set_active_roundabout_gate(self, active_gate):
        """Level 2 helper: opens one selected gate and closes the rest."""
        self.roundabout_gates = {
            "left": active_gate == "left",
            "right": active_gate == "right",
            "top": active_gate == "top",
            "bottom": active_gate == "bottom",
        }

    def set_default_roundabout_gates(self):
        """Level 2 starts with two readable open gates, not all gates."""
        self.roundabout_gates = {
            "left": True,
            "right": False,
            "top": False,
            "bottom": True,
        }

    def toggle_roundabout_gate(self, gate_name):
        """
        Level 2 core rule:
        At most two entrances may be open at the same time.
        If the player opens a third gate, the oldest currently open gate closes.
        This keeps the roundabout close to real traffic flow without becoming
        chaotic or automatic.
        """
        if gate_name not in self.roundabout_gates:
            return

        open_gates = [gate for gate, is_open in self.roundabout_gates.items() if is_open]

        if self.roundabout_gates[gate_name]:
            # Keep at least one gate open so the player cannot freeze the level.
            if len(open_gates) > 1:
                self.roundabout_gates[gate_name] = False
            return

        if len(open_gates) >= 2:
            # Close one older open gate, then open the requested one.
            gate_to_close = open_gates[0]
            self.roundabout_gates[gate_to_close] = False

        self.roundabout_gates[gate_name] = True

    def count_active_roundabout_cars(self):
        count = 0
        for car in self.cars:
            if getattr(car, "phase", "approach") in ["circle", "exit_lane", "exit"]:
                count += 1
        return count

    def get_roundabout_gate_name(self, car):
        gate_map = {
            "right": "left",
            "left": "right",
            "down": "top",
            "up": "bottom",
        }
        return gate_map.get(car.original_direction, "left")

    def is_gate_open_for_car(self, car):
        gate_name = self.get_roundabout_gate_name(car)
        return self.roundabout_gates.get(gate_name, True)

    def is_roundabout_busy_for_entry(self, current_car):
        if getattr(current_car, "phase", "approach") != "approach":
            return False

        if not getattr(current_car, "roundabout_ready", False):
            if hasattr(current_car, "setup_roundabout"):
                current_car.setup_roundabout()

        entry_target = getattr(current_car, "approach_target", None)
        if entry_target is None:
            return False

        # Keep the roundabout readable but still closer to a real roundabout:
        # a few cars may circulate at the same time, but not too many.
        if self.count_active_roundabout_cars() >= 3:
            return True

        entry_x, entry_y = entry_target

        for other_car in self.cars:
            if other_car == current_car:
                continue

            other_phase = getattr(other_car, "phase", "approach")
            if other_phase == "approach":
                continue

            dx_to_entry = other_car.rect.centerx - entry_x
            dy_to_entry = other_car.rect.centery - entry_y
            distance_to_entry = (dx_to_entry * dx_to_entry + dy_to_entry * dy_to_entry) ** 0.5

            dx_to_car = other_car.rect.centerx - current_car.rect.centerx
            dy_to_car = other_car.rect.centery - current_car.rect.centery
            distance_to_car = (dx_to_car * dx_to_car + dy_to_car * dy_to_car) ** 0.5

            if other_phase in ["circle", "exit_lane", "exit"]:
                # A car may enter only when its entry area is clear.
                # This is a clear rule, not hidden over-protection.
                if distance_to_entry < 165:
                    return True

        return False

    def is_roundabout_car_blocked(self, current_car):
        current_phase = getattr(current_car, "phase", "approach")
        same_lane_distance = 185

        if current_phase in ["circle", "exit_lane", "exit"]:
            return False

        if current_phase == "approach":
            # Level 2 challenge rule:
            # A car can approach only if its selected gate is open.
            # The player switches gates using W/A/S/D.
            if not self.is_gate_open_for_car(current_car):
                return True

            # Even with the correct gate open, do not let a new car enter
            # if the entry area is crowded. This keeps the roundabout readable.
            if self.is_roundabout_busy_for_entry(current_car):
                return True

            for other_car in self.cars:
                if other_car == current_car:
                    continue

                if getattr(other_car, "phase", "approach") != "approach":
                    continue

                if other_car.original_direction != current_car.original_direction:
                    continue

                dx = other_car.rect.centerx - current_car.rect.centerx
                dy = other_car.rect.centery - current_car.rect.centery
                distance = (dx * dx + dy * dy) ** 0.5

                if current_car.original_direction == "right":
                    same_lane = abs(other_car.rect.centery - current_car.rect.centery) < 35
                    in_front = other_car.rect.centerx > current_car.rect.centerx
                elif current_car.original_direction == "left":
                    same_lane = abs(other_car.rect.centery - current_car.rect.centery) < 35
                    in_front = other_car.rect.centerx < current_car.rect.centerx
                elif current_car.original_direction == "down":
                    same_lane = abs(other_car.rect.centerx - current_car.rect.centerx) < 35
                    in_front = other_car.rect.centery > current_car.rect.centery
                else:
                    same_lane = abs(other_car.rect.centerx - current_car.rect.centerx) < 35
                    in_front = other_car.rect.centery < current_car.rect.centery

                if same_lane and in_front and distance < same_lane_distance:
                    return True

        return False

    def check_level_two_collisions(self):
        if self.level != 2:
            return

        if self.space is not None:
            for i in range(len(self.cars)):
                for j in range(i + 1, len(self.cars)):
                    car1 = self.cars[i]
                    car2 = self.cars[j]

                    if not getattr(car1, "use_physics", False) or not getattr(car2, "use_physics", False):
                        continue
                    if car1.shape is None or car2.shape is None:
                        continue
                    if self.should_ignore_level_two_contact(car1, car2):
                        continue

                    try:
                        contact = car1.shape.shapes_collide(car2.shape)
                        if len(contact.points) > 0:
                            self.start_crash(car1, car2)
                            return
                    except Exception:
                        pass

        for i in range(len(self.cars)):
            for j in range(i + 1, len(self.cars)):
                car1 = self.cars[i]
                car2 = self.cars[j]

                if self.should_ignore_level_two_contact(car1, car2):
                    continue

                dx = car1.rect.centerx - car2.rect.centerx
                dy = car1.rect.centery - car2.rect.centery
                distance = (dx * dx + dy * dy) ** 0.5

                if distance < 45:
                    self.start_crash(car1, car2)
                    return

    def should_ignore_level_two_contact(self, car1, car2):
        phase1 = getattr(car1, "phase", "approach")
        phase2 = getattr(car2, "phase", "approach")

        if phase1 == "approach" or phase2 == "approach":
            return True

        if getattr(car1, "exit_direction", None) == getattr(car2, "exit_direction", None):
            dx = car1.rect.centerx - car2.rect.centerx
            dy = car1.rect.centery - car2.rect.centery
            distance = (dx * dx + dy * dy) ** 0.5
            if distance < 42:
                return True

        return False

    def draw_level_two_map(self):
        self.screen.fill((105, 180, 110))

        center_x = WIDTH // 2
        center_y = HEIGHT // 2

        road_color = (82, 86, 92)
        road_dark = (60, 64, 70)
        road_edge = (55, 60, 65)
        grass_light = (135, 205, 130)
        grass_dark = (80, 155, 85)
        line_yellow = (240, 210, 80)
        white = (235, 235, 235)

        road_width = 170
        outer_radius = 185
        inner_radius = 92

        pygame.draw.circle(self.screen, grass_light, (120, 120), 65)
        pygame.draw.circle(self.screen, grass_light, (WIDTH - 120, 120), 65)
        pygame.draw.circle(self.screen, grass_light, (130, HEIGHT - 115), 70)
        pygame.draw.circle(self.screen, grass_light, (WIDTH - 135, HEIGHT - 115), 70)

        pygame.draw.rect(self.screen, road_color, (0, center_y - road_width // 2, WIDTH, road_width))
        pygame.draw.rect(self.screen, road_color, (center_x - road_width // 2, 0, road_width, HEIGHT))

        pygame.draw.circle(self.screen, road_dark, (center_x, center_y), outer_radius + 8)
        pygame.draw.circle(self.screen, road_color, (center_x, center_y), outer_radius)

        pygame.draw.circle(self.screen, grass_dark, (center_x, center_y), inner_radius)
        pygame.draw.circle(self.screen, (120, 195, 105), (center_x, center_y), inner_radius - 12)

        pygame.draw.circle(self.screen, (235, 220, 85), (center_x, center_y), 14)
        for angle in range(0, 360, 45):
            vec = pygame.math.Vector2(32, 0).rotate(angle)
            pygame.draw.circle(self.screen, (245, 150, 120), (center_x + int(vec.x), center_y + int(vec.y)), 9)

        pygame.draw.circle(self.screen, road_edge, (center_x, center_y), outer_radius, 5)
        pygame.draw.circle(self.screen, road_edge, (center_x, center_y), inner_radius, 5)
        pygame.draw.circle(self.screen, line_yellow, (center_x, center_y), 135, 4)

        pygame.draw.line(self.screen, road_edge, (0, center_y - road_width // 2), (center_x - outer_radius, center_y - road_width // 2), 4)
        pygame.draw.line(self.screen, road_edge, (0, center_y + road_width // 2), (center_x - outer_radius, center_y + road_width // 2), 4)
        pygame.draw.line(self.screen, road_edge, (center_x + outer_radius, center_y - road_width // 2), (WIDTH, center_y - road_width // 2), 4)
        pygame.draw.line(self.screen, road_edge, (center_x + outer_radius, center_y + road_width // 2), (WIDTH, center_y + road_width // 2), 4)

        pygame.draw.line(self.screen, road_edge, (center_x - road_width // 2, 0), (center_x - road_width // 2, center_y - outer_radius), 4)
        pygame.draw.line(self.screen, road_edge, (center_x + road_width // 2, 0), (center_x + road_width // 2, center_y - outer_radius), 4)
        pygame.draw.line(self.screen, road_edge, (center_x - road_width // 2, center_y + outer_radius), (center_x - road_width // 2, HEIGHT), 4)
        pygame.draw.line(self.screen, road_edge, (center_x + road_width // 2, center_y + outer_radius), (center_x + road_width // 2, HEIGHT), 4)

        for x in range(30, center_x - outer_radius - 20, 90):
            pygame.draw.rect(self.screen, line_yellow, (x, center_y - 4, 45, 8), border_radius=3)

        for x in range(center_x + outer_radius + 20, WIDTH - 30, 90):
            pygame.draw.rect(self.screen, line_yellow, (x, center_y - 4, 45, 8), border_radius=3)

        for y in range(30, center_y - outer_radius - 20, 90):
            pygame.draw.rect(self.screen, line_yellow, (center_x - 4, y, 8, 45), border_radius=3)

        for y in range(center_y + outer_radius + 20, HEIGHT - 30, 90):
            pygame.draw.rect(self.screen, line_yellow, (center_x - 4, y, 8, 45), border_radius=3)

        pygame.draw.rect(self.screen, white, (center_x - 190, center_y + 72, 60, 6), border_radius=2)
        pygame.draw.rect(self.screen, white, (center_x + 130, center_y - 78, 60, 6), border_radius=2)
        pygame.draw.rect(self.screen, white, (center_x - 78, center_y - 190, 6, 60), border_radius=2)
        pygame.draw.rect(self.screen, white, (center_x + 72, center_y + 130, 6, 60), border_radius=2)

        self.draw_yield_triangle(center_x - 155, center_y + 110, 0)
        self.draw_yield_triangle(center_x + 155, center_y - 110, 180)
        self.draw_yield_triangle(center_x - 110, center_y - 155, -90)
        self.draw_yield_triangle(center_x + 110, center_y + 155, 90)

        self.draw_entry_gate_indicator(center_x - 155, center_y + 78, self.roundabout_gates["left"], "A")
        self.draw_entry_gate_indicator(center_x + 155, center_y - 78, self.roundabout_gates["right"], "D")
        self.draw_entry_gate_indicator(center_x - 78, center_y - 155, self.roundabout_gates["top"], "W")
        self.draw_entry_gate_indicator(center_x + 78, center_y + 155, self.roundabout_gates["bottom"], "S")

        self.draw_roundabout_sign(center_x - 245, center_y + 115)
        self.draw_roundabout_sign(center_x + 230, center_y - 145)
        self.draw_roundabout_sign(center_x - 145, center_y - 245)
        self.draw_roundabout_sign(center_x + 145, center_y + 225)

        tree_positions = [
            (105, 105), (210, 90), (820, 105), (910, 205),
            (105, 580), (235, 610), (800, 585), (920, 560)
        ]

        for x, y in tree_positions:
            self.draw_tree(x, y)

    def draw_entry_gate_indicator(self, x, y, is_open, key_label):
        color = (70, 210, 95) if is_open else (230, 70, 70)
        pygame.draw.circle(self.screen, (255, 255, 255), (x, y), 15)
        pygame.draw.circle(self.screen, color, (x, y), 12)
        pygame.draw.circle(self.screen, (45, 70, 90), (x, y), 15, 2)

        font = pygame.font.SysFont("arial", 15, bold=True)
        label = font.render(key_label, True, (255, 255, 255))
        self.screen.blit(label, label.get_rect(center=(x, y)))

    def draw_tree(self, x, y):
        pygame.draw.rect(self.screen, (95, 60, 30), (x - 5, y + 12, 10, 22))
        pygame.draw.circle(self.screen, (55, 140, 75), (x, y), 22)
        pygame.draw.circle(self.screen, (80, 170, 90), (x - 9, y - 7), 12)
        pygame.draw.circle(self.screen, (80, 170, 90), (x + 9, y - 6), 12)

    def draw_yield_triangle(self, x, y, angle):
        points = [(0, -15), (-14, 12), (14, 12)]
        rotated_points = []

        for px, py in points:
            vec = pygame.math.Vector2(px, py).rotate(angle)
            rotated_points.append((x + int(vec.x), y + int(vec.y)))

        pygame.draw.polygon(self.screen, (245, 245, 245), rotated_points)
        pygame.draw.polygon(self.screen, (210, 50, 50), rotated_points, 4)

    def draw_roundabout_sign(self, x, y):
        pygame.draw.circle(self.screen, (45, 110, 190), (x, y), 18)
        pygame.draw.circle(self.screen, (245, 245, 245), (x, y), 18, 3)
        pygame.draw.arc(self.screen, (245, 245, 245), (x - 9, y - 9, 18, 18), 0.2, 5.2, 3)
        pygame.draw.polygon(self.screen, (245, 245, 245), [(x + 8, y - 7), (x + 14, y - 2), (x + 6, y + 1)])