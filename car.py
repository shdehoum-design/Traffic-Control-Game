import pygame
import random
import math
from settings import WIDTH, HEIGHT

try:
    import pymunk
except ImportError:
    pymunk = None


class Car:
    def __init__(self, x, y, direction, speed, color=(220, 70, 70)):
        self.direction = direction
        self.original_direction = direction
        self.speed = speed
        self.color = color

        self.passed = False
        self.crossed_stop_line = False
        self.is_moving = False
        self.wheel_angle = 0

        self.angle = self.get_angle_from_direction(direction)

        self.rect = pygame.Rect(x, y, 66, 36)
        self.x = float(self.rect.centerx)
        self.y = float(self.rect.centery)

        # -----------------------------
        # Optional Pymunk physics support
        # -----------------------------
        self.use_physics = False
        self.body = None
        self.shape = None
        self.physics_target = None
        self.physics_max_force = 1050

        # Level 2 Roundabout
        self.roundabout_ready = False
        self.phase = "approach"

        exit_choices = {
            "right": ["up", "left", "down"],
            "left": ["down", "right", "up"],
            "up": ["left", "down", "right"],
            "down": ["right", "up", "left"],
        }
        self.exit_direction = random.choice(exit_choices[direction])

        self.center_x = WIDTH // 2
        self.center_y = HEIGHT // 2
        self.circle_radius = 150

        self.current_angle = 0
        self.exit_angle = 0
        self.circle_travel = 0

        self.approach_target = None

        # Level 2 approach path:
        # Cars first drive straight on their road lane, then gently enter the roundabout.
        # This keeps spawned cars visually straight instead of tilted diagonally.
        self.approach_lane_point = None
        self.approach_step = "lane"

        # Safer exit path: two-step exit to avoid crossing entry lanes diagonally
        self.exit_lane_point = None
        self.exit_target = None

    # =========================================================
    # Basic direction / setup
    # =========================================================
    def get_angle_from_direction(self, direction):
        if direction == "right":
            return 0
        if direction == "left":
            return 180
        if direction == "up":
            return 90
        if direction == "down":
            return -90
        return 0

    def setup_roundabout(self):
        # Entry positions on the circle
        entry_angle_map = {
            "right": 180,  # from left road
            "up": 90,     # from bottom road
            "left": 0,    # from right road
            "down": 270,  # from top road
        }

        # Exit positions on the circle
        exit_angle_map = {
            "right": 0,
            "up": 270,
            "left": 180,
            "down": 90,
        }

        self.current_angle = entry_angle_map[self.original_direction]
        self.exit_angle = exit_angle_map[self.exit_direction]
        self.circle_travel = 0

        entry_rad = math.radians(self.current_angle)
        self.approach_target = (
            self.center_x + math.cos(entry_rad) * self.circle_radius,
            self.center_y + math.sin(entry_rad) * self.circle_radius,
        )

        # First waypoint keeps the car moving straight on its lane before it enters.
        self.approach_lane_point = {
            "right": (self.center_x - 230, self.center_y + 55),
            "left": (self.center_x + 230, self.center_y - 55),
            "up": (self.center_x + 55, self.center_y + 230),
            "down": (self.center_x - 55, self.center_y - 230),
        }[self.original_direction]

        self.exit_lane_point = {
            "right": (self.center_x + 230, self.center_y + 55),
            "left": (self.center_x - 230, self.center_y - 55),
            "up": (self.center_x + 55, self.center_y - 230),
            "down": (self.center_x - 55, self.center_y + 230),
        }[self.exit_direction]

        self.exit_target = {
            "right": (WIDTH + 180, self.center_y + 55),
            "left": (-180, self.center_y - 55),
            "up": (self.center_x + 55, -180),
            "down": (self.center_x - 55, HEIGHT + 180),
        }[self.exit_direction]

        self.phase = "approach"
        self.approach_step = "lane"
        self.angle = self.get_angle_from_direction(self.original_direction)
        self.roundabout_ready = True

    # =========================================================
    # Pymunk physics methods
    # =========================================================
    def enable_physics(self, space):
        """
        Gives this car a Pymunk body and shape.
        This is mainly used for Level 2.
        """
        if pymunk is None:
            return

        if self.body is not None:
            return

        mass = 1.0
        # Smaller collision box than the drawn car.
        # This prevents fake crashes and visual stacking.
        width = 52
        height = 28
        moment = pymunk.moment_for_box(mass, (width, height))

        self.body = pymunk.Body(mass, moment)
        self.body.position = (self.x, self.y)
        self.body.angle = math.radians(-self.angle)

        self.shape = pymunk.Poly.create_box(self.body, (width, height))
        self.shape.elasticity = 0.02
        self.shape.friction = 1.0
        self.shape.collision_type = 1
        self.shape.car_ref = self

        space.add(self.body, self.shape)
        self.use_physics = True

    def remove_physics(self, space):
        if pymunk is None:
            return

        if self.body is not None and self.shape is not None:
            try:
                space.remove(self.body, self.shape)
            except Exception:
                pass

        self.body = None
        self.shape = None
        self.use_physics = False

    def sync_from_physics(self):
        """
        Updates pygame rect and drawing angle from Pymunk body.
        """
        if not self.use_physics or self.body is None:
            return

        old_x, old_y = self.x, self.y

        self.x = float(self.body.position.x)
        self.y = float(self.body.position.y)
        self.rect.center = (int(self.x), int(self.y))

        self.angle = -math.degrees(self.body.angle)

        self.is_moving = (
            abs(self.x - old_x) > 0.1
            or abs(self.y - old_y) > 0.1
        )

        if self.is_moving:
            self.wheel_angle = (self.wheel_angle + 18) % 360

    def apply_force_towards(self, target, keep_angle=None):
        """
        Smooth physics movement towards a target point.
        If keep_angle is provided, the car keeps a straight visual direction
        while moving toward the target.
        """
        if not self.use_physics or self.body is None:
            return False

        tx, ty = target
        px, py = self.body.position

        dx = tx - px
        dy = ty - py
        dist = math.hypot(dx, dy)

        if dist < 14:
            self.body.velocity = self.body.velocity * 0.45
            return True

        nx = dx / dist
        ny = dy / dist

        desired_speed = self.speed * 52
        desired_vx = nx * desired_speed
        desired_vy = ny * desired_speed

        current_vx, current_vy = self.body.velocity
        force_x = (desired_vx - current_vx) * 12
        force_y = (desired_vy - current_vy) * 12

        force_length = math.hypot(force_x, force_y)
        if force_length > self.physics_max_force:
            scale = self.physics_max_force / force_length
            force_x *= scale
            force_y *= scale

        self.body.apply_force_at_world_point(
            (force_x, force_y),
            self.body.position
        )

        if keep_angle is None:
            target_angle = math.atan2(dy, dx)
            self.body.angle = target_angle
        else:
            self.body.angle = math.radians(-keep_angle)

        return False

    def update_roundabout_physics(self):
        """
        Pymunk-based movement for Level 2.
        The collision itself will be handled inside game.py.
        """
        if not self.roundabout_ready:
            self.setup_roundabout()

        if not self.use_physics:
            self.update_roundabout()
            return

        if self.phase == "approach":
            straight_angle = self.get_angle_from_direction(self.original_direction)

            if self.approach_step == "lane":
                arrived = self.apply_force_towards(
                    self.approach_lane_point,
                    keep_angle=straight_angle,
                )
                if arrived:
                    self.approach_step = "entry"
            else:
                arrived = self.apply_force_towards(self.approach_target)
                if arrived:
                    self.phase = "circle"

        elif self.phase == "circle":
            angular_speed = self.speed * 0.30

            self.current_angle += angular_speed
            self.circle_travel += angular_speed

            rad = math.radians(self.current_angle)
            target = (
                self.center_x + math.cos(rad) * self.circle_radius,
                self.center_y + math.sin(rad) * self.circle_radius,
            )

            self.apply_force_towards(target)

            if self.should_exit_roundabout():
                self.phase = "exit_lane"

        elif self.phase == "exit_lane":
            arrived = self.apply_force_towards(self.exit_lane_point)
            if arrived:
                self.phase = "exit"

        elif self.phase == "exit":
            self.apply_force_towards(self.exit_target)

        self.sync_from_physics()

    # =========================================================
    # Update methods
    # =========================================================
    def update(self, traffic_light, level=1):
        if level == 2:
            if self.use_physics:
                self.update_roundabout_physics()
            else:
                self.update_roundabout()
        else:
            self.update_normal_intersection(traffic_light)

    def update_normal_intersection(self, traffic_light):
        self.is_moving = False

        center_x = WIDTH // 2
        center_y = HEIGHT // 2
        intersection_half = 90
        stop_gap = 18

        stop_lines = {
            "right": center_x - intersection_half - stop_gap,
            "left": center_x + intersection_half + stop_gap,
            "down": center_y - intersection_half - stop_gap,
            "up": center_y + intersection_half + stop_gap,
        }

        is_green = traffic_light.is_green(self.direction)

        if self.direction == "right":
            before_stop_line = self.rect.right < stop_lines["right"]
        elif self.direction == "left":
            before_stop_line = self.rect.left > stop_lines["left"]
        elif self.direction == "down":
            before_stop_line = self.rect.bottom < stop_lines["down"]
        elif self.direction == "up":
            before_stop_line = self.rect.top > stop_lines["up"]
        else:
            before_stop_line = True

        can_move = before_stop_line or is_green or self.crossed_stop_line
        if not can_move:
            return

        if is_green and not before_stop_line:
            self.crossed_stop_line = True

        old_x, old_y = self.rect.x, self.rect.y

        if self.direction == "right":
            self.rect.x += self.speed
        elif self.direction == "left":
            self.rect.x -= self.speed
        elif self.direction == "down":
            self.rect.y += self.speed
        elif self.direction == "up":
            self.rect.y -= self.speed

        self.x, self.y = self.rect.center
        self.is_moving = (self.rect.x != old_x or self.rect.y != old_y)

        if self.is_moving:
            self.wheel_angle = (self.wheel_angle + 18) % 360

    def move_towards(self, target, keep_angle=None):
        tx, ty = target
        dx = tx - self.x
        dy = ty - self.y
        dist = math.hypot(dx, dy)

        if dist < self.speed + 1:
            self.x = tx
            self.y = ty
            return True

        self.x += (dx / dist) * self.speed
        self.y += (dy / dist) * self.speed

        if keep_angle is None:
            self.angle = -math.degrees(math.atan2(dy, dx))
        else:
            self.angle = keep_angle
        return False

    def should_exit_roundabout(self):
        current = self.current_angle % 360
        target = self.exit_angle % 360
        diff = abs((current - target + 180) % 360 - 180)

        # Minimum travel prevents cars from instantly exiting at the entry side.
        return self.circle_travel > 95 and diff < 6

    def update_roundabout(self):
        if not self.roundabout_ready:
            self.setup_roundabout()

        old_x, old_y = self.x, self.y

        if self.phase == "approach":
            straight_angle = self.get_angle_from_direction(self.original_direction)

            if self.approach_step == "lane":
                arrived = self.move_towards(
                    self.approach_lane_point,
                    keep_angle=straight_angle,
                )
                if arrived:
                    self.approach_step = "entry"
            else:
                arrived = self.move_towards(self.approach_target)
                if arrived:
                    self.phase = "circle"

        elif self.phase == "circle":
            angular_speed = self.speed * 0.30

            self.current_angle += angular_speed
            self.circle_travel += angular_speed

            rad = math.radians(self.current_angle)
            self.x = self.center_x + math.cos(rad) * self.circle_radius
            self.y = self.center_y + math.sin(rad) * self.circle_radius

            self.angle = -self.current_angle - 90

            if self.should_exit_roundabout():
                self.phase = "exit_lane"

        elif self.phase == "exit_lane":
            arrived = self.move_towards(self.exit_lane_point)
            if arrived:
                self.phase = "exit"

        elif self.phase == "exit":
            self.move_towards(self.exit_target)

        self.rect.center = (int(self.x), int(self.y))
        self.is_moving = (abs(self.x - old_x) > 0.1 or abs(self.y - old_y) > 0.1)

        if self.is_moving:
            self.wheel_angle = (self.wheel_angle + 18) % 360

    def is_outside_screen(self):
        return (
            self.rect.right < -130
            or self.rect.left > WIDTH + 130
            or self.rect.bottom < -130
            or self.rect.top > HEIGHT + 130
        )

    # =========================================================
    # Drawing methods
    # =========================================================
    def draw_wheel(self, surface, cx, cy, r):
        pygame.draw.circle(surface, (15, 15, 15), (cx, cy), r)
        pygame.draw.circle(surface, (100, 100, 100), (cx, cy), max(r - 3, 2))

        if self.is_moving:
            if self.wheel_angle < 90 or 180 <= self.wheel_angle < 270:
                pygame.draw.line(surface, (25, 25, 25), (cx - r + 2, cy), (cx + r - 2, cy), 2)
            else:
                pygame.draw.line(surface, (25, 25, 25), (cx, cy - r + 2), (cx, cy + r - 2), 2)

    def create_car_surface(self):
        car_w = 66
        car_h = 36
        surface = pygame.Surface((car_w + 18, car_h + 18), pygame.SRCALPHA)

        x = 9
        y = 9
        w = car_w
        h = car_h

        dark = tuple(max(c - 55, 0) for c in self.color)
        light = tuple(min(c + 55, 255) for c in self.color)

        pygame.draw.ellipse(surface, (0, 0, 0, 80), (x + 3, y + 8, w, h))
        pygame.draw.rect(surface, self.color, (x, y, w, h), border_radius=12)

        pygame.draw.rect(surface, light, (x + 8, y + 5, w - 16, 7), border_radius=5)
        pygame.draw.rect(surface, dark, (x + 8, y + h - 10, w - 16, 8), border_radius=5)

        cabin = pygame.Rect(x + 22, y + 8, 24, 20)
        pygame.draw.rect(surface, (170, 220, 240), cabin, border_radius=7)
        pygame.draw.line(surface, (235, 250, 255), (x + 26, y + 10), (x + 42, y + 27), 2)

        pygame.draw.rect(surface, (255, 235, 120), (x + w - 5, y + 10, 4, 7), border_radius=2)
        pygame.draw.rect(surface, (255, 235, 120), (x + w - 5, y + h - 17, 4, 7), border_radius=2)

        pygame.draw.rect(surface, (130, 25, 25), (x + 1, y + 10, 4, 7), border_radius=2)
        pygame.draw.rect(surface, (130, 25, 25), (x + 1, y + h - 17, 4, 7), border_radius=2)

        self.draw_wheel(surface, x + 16, y + 3, 5)
        self.draw_wheel(surface, x + w - 16, y + 3, 5)
        self.draw_wheel(surface, x + 16, y + h - 3, 5)
        self.draw_wheel(surface, x + w - 16, y + h - 3, 5)

        return surface

    def draw(self, screen):
        car_surface = self.create_car_surface()
        rotated = pygame.transform.rotate(car_surface, self.angle)
        draw_rect = rotated.get_rect(center=self.rect.center)
        screen.blit(rotated, draw_rect)