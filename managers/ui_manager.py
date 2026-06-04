import pygame
from settings import *
from levels.base import LevelBase


class UIManager(LevelBase):
    """Draws menus, HUD, and feedback screens."""

    def draw_start(self):
        self.draw_menu_background()

        title_surface = self.title_font.render("TRAFFIC HERO", True, (255, 255, 255))
        scaled_size = (
            int(title_surface.get_width() * self.title_scale),
            int(title_surface.get_height() * self.title_scale)
        )
        title_scaled = pygame.transform.scale(title_surface, scaled_size)
        self.screen.blit(title_scaled, title_scaled.get_rect(center=(WIDTH // 2, 90)))

        subtitle = self.subtitle_font.render("Control the traffic. Keep the city safe!", True, (245, 245, 245))
        self.screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 150)))

        self.draw_button(self.start_button, "START GAME")
        self.draw_button(self.how_button, "HOW TO PLAY")
        self.draw_button(self.exit_button, "EXIT")

    def draw_menu_background(self):
        self.screen.blit(self.background, (0, 0))

        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(90)
        overlay.fill((20, 50, 70))
        self.screen.blit(overlay, (0, 0))

        self.draw_menu_traffic_light()

    def animate_title(self):
        self.title_scale += 0.002 * self.scale_direction

        if self.title_scale > 1.05:
            self.scale_direction = -1
        elif self.title_scale < 0.98:
            self.scale_direction = 1

    def update_menu_light(self):
        self.menu_light_timer += 1

        if self.menu_light_timer < 90:
            self.menu_light_color = "green"
        elif self.menu_light_timer < 120:
            self.menu_light_color = "yellow"
        elif self.menu_light_timer < 210:
            self.menu_light_color = "red"
        else:
            self.menu_light_timer = 0

    def draw_menu_traffic_light(self):
        x, y = 90, HEIGHT - 150

        pygame.draw.rect(self.screen, (35, 35, 35), (x, y, 45, 105), border_radius=12)

        colors = {
            "red": (230, 60, 60) if self.menu_light_color == "red" else (90, 40, 40),
            "yellow": (240, 200, 60) if self.menu_light_color == "yellow" else (90, 80, 35),
            "green": (60, 200, 90) if self.menu_light_color == "green" else (35, 90, 45),
        }

        pygame.draw.circle(self.screen, colors["red"], (x + 22, y + 25), 10)
        pygame.draw.circle(self.screen, colors["yellow"], (x + 22, y + 52), 10)
        pygame.draw.circle(self.screen, colors["green"], (x + 22, y + 79), 10)

    def draw_button(self, rect, text):
        mouse_pos = pygame.mouse.get_pos()
        is_hovered = rect.collidepoint(mouse_pos)

        fill_color = (255, 255, 255) if not is_hovered else (235, 250, 255)
        border_color = (45, 120, 170)

        pygame.draw.rect(self.screen, fill_color, rect, border_radius=18)
        pygame.draw.rect(self.screen, border_color, rect, 4, border_radius=18)

        label = self.button_font.render(text, True, (35, 85, 120))
        self.screen.blit(label, label.get_rect(center=rect.center))

    def draw_how_to_play(self):
        self.draw_menu_background()

        panel_rect = pygame.Rect(0, 0, 760, 470)
        panel_rect.center = (WIDTH // 2, HEIGHT // 2)

        shadow = panel_rect.copy()
        shadow.x += 8
        shadow.y += 8
        pygame.draw.rect(self.screen, (0, 0, 0), shadow, border_radius=24)

        pygame.draw.rect(self.screen, (250, 255, 255), panel_rect, border_radius=24)
        pygame.draw.rect(self.screen, (45, 120, 170), panel_rect, 5, border_radius=24)

        title = self.title_font.render("HOW TO PLAY", True, (35, 70, 90))
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, panel_rect.top + 60)))

        rules = [
            ("light", "Level 1: Press SPACE to switch traffic lights."),
            ("score", "Level 1: Pass cars before the timer ends."),
            ("car", "Level 2: Use W/A/S/D to open up to two roundabout gates."),
            ("light", "Level 3: Press SPACE to switch the one-lane bridge direction."),
            ("stage", "Complete 3 levels. Each level has 3 stages."),
        ]

        start_y = panel_rect.top + 130

        for i, (icon, text) in enumerate(rules):
            y = start_y + i * 55
            self.draw_rule_icon(icon, panel_rect.left + 85, y)
            rule_text = self.rule_font.render(text, True, (35, 70, 90))
            self.screen.blit(rule_text, (panel_rect.left + 135, y - 14))

        self.draw_button(self.back_button, "BACK")

    def draw_rule_icon(self, icon_type, x, y):
        pygame.draw.circle(self.screen, (225, 245, 255), (x, y), 22)
        pygame.draw.circle(self.screen, (45, 120, 170), (x, y), 22, 3)

        if icon_type == "light":
            pygame.draw.rect(self.screen, (40, 40, 40), (x - 8, y - 16, 16, 32), border_radius=5)
            pygame.draw.circle(self.screen, (230, 60, 60), (x, y - 9), 4)
            pygame.draw.circle(self.screen, (240, 200, 60), (x, y), 4)
            pygame.draw.circle(self.screen, (60, 190, 90), (x, y + 9), 4)

        elif icon_type == "car":
            pygame.draw.rect(self.screen, (70, 150, 220), (x - 15, y - 8, 30, 16), border_radius=5)
            pygame.draw.circle(self.screen, (35, 35, 35), (x - 9, y + 8), 4)
            pygame.draw.circle(self.screen, (35, 35, 35), (x + 9, y + 8), 4)

        elif icon_type == "score":
            pygame.draw.polygon(self.screen, (245, 190, 55), [
                (x, y - 15), (x + 5, y - 5), (x + 16, y - 5),
                (x + 8, y + 3), (x + 11, y + 14), (x, y + 8),
                (x - 11, y + 14), (x - 8, y + 3), (x - 16, y - 5),
                (x - 5, y - 5)
            ])

        elif icon_type == "stage":
            pygame.draw.rect(self.screen, (80, 180, 110), (x - 12, y - 12, 24, 24), border_radius=6)
            check = pygame.font.SysFont("arial", 22, bold=True).render("✓", True, (255, 255, 255))
            self.screen.blit(check, check.get_rect(center=(x, y)))

    def draw_playing(self):
        if self.level == 1:
            self.game.level_one.draw_level_one_map()
            center_x = WIDTH // 2
            center_y = HEIGHT // 2
            self.game.level_one.draw_game_traffic_lights(center_x, center_y)
        elif self.level == 2:
            self.game.level_two.draw_level_two_map()
        else:
            self.game.level_three.draw_level_three_map()
            center_x = WIDTH // 2
            center_y = HEIGHT // 2
            self.game.level_three.draw_t_junction_lights(center_x, center_y)

        for car in self.cars:
            car.draw(self.screen)

        hud_height = 115 if self.level in [1, 2, 3] else 90
        hud_width = 390 if self.level in [1, 2, 3] else 340
        pygame.draw.rect(self.screen, (255, 255, 255), (20, 20, hud_width, hud_height), border_radius=18)
        pygame.draw.rect(self.screen, (45, 120, 170), (20, 20, hud_width, hud_height), 4, border_radius=18)

        font = pygame.font.SysFont("arial", 24, bold=True)
        self.screen.blit(font.render(f"Level {self.level} - Stage {self.stage}", True, (35, 70, 90)), (42, 35))
        self.screen.blit(font.render(f"Score: {self.score}", True, (35, 70, 90)), (42, 62))
        self.screen.blit(font.render(f"Cars: {self.cars_passed}/{self.target_cars}", True, (35, 70, 90)), (185, 62))

        if self.level in [1, 2, 3]:
            remaining_seconds = max(0, self.stage_timer // FPS)
            time_color = (230, 70, 70) if remaining_seconds <= 10 else (35, 70, 90)
            self.screen.blit(font.render(f"Time: {remaining_seconds}s", True, time_color), (42, 92))

        if self.level == 2:
            font2 = pygame.font.SysFont("arial", 20, bold=True)
            font3 = pygame.font.SysFont("arial", 18, bold=True)

            self.screen.blit(font2.render("Choose gates: W=Top  A=Left  S=Bottom  D=Right", True, (255, 255, 255)), (350, 28))

            self.draw_gate_status_box(390, 58, "W Top", self.roundabout_gates["top"], font3)
            self.draw_gate_status_box(500, 58, "A Left", self.roundabout_gates["left"], font3)
            self.draw_gate_status_box(610, 58, "S Bottom", self.roundabout_gates["bottom"], font3)
            self.draw_gate_status_box(740, 58, "D Right", self.roundabout_gates["right"], font3)

        elif self.level == 3:
            font2 = pygame.font.SysFont("arial", 20, bold=True)
            direction_text = "Top to Bottom" if self.bridge_direction == "down" else "Bottom to Top"
            self.screen.blit(font2.render("Bridge Control", True, (255, 255, 255)), (50, 125))
            self.screen.blit(font2.render("Press SPACE to switch bridge direction", True, (255, 255, 255)), (350, 28))
            self.screen.blit(font2.render(f"Open Direction: {direction_text}", True, (255, 230, 80)), (350, 55))

    def draw_gate_status_box(self, x, y, label, is_open, font):
        color = (70, 190, 90) if is_open else (220, 70, 70)
        text = f"{label}: {'OPEN' if is_open else 'STOP'}"

        box = pygame.Rect(x, y, 105, 34)
        if "Bottom" in label:
            box.width = 125

        pygame.draw.rect(self.screen, (255, 255, 255), box, border_radius=10)
        pygame.draw.rect(self.screen, color, box, 3, border_radius=10)
        self.screen.blit(font.render(text, True, color), (box.x + 8, box.y + 8))

    def draw_crash_animation(self):
        self.draw_playing()

        # Natural accident effect:
        # no X, no explosion, no text, no warning badge.
        # The cars stay almost in place with a small realistic tilt.
        if self.crash_flash_timer > 0:
            flash = pygame.Surface((WIDTH, HEIGHT))
            flash.set_alpha(45)
            flash.fill((210, 45, 45))
            self.screen.blit(flash, (0, 0))

        for index, car in enumerate(self.crash_cars):
            direction = -1 if index == 0 else 1
            angle = 8 * direction
            self.draw_crashed_car(car, 0, angle)

    def draw_crashed_car(self, car, slide, angle):
        car_surface = car.create_car_surface()
        rotated = pygame.transform.rotate(car_surface, car.angle + angle)
        draw_rect = rotated.get_rect(center=(car.rect.centerx + slide, car.rect.centery))
        self.screen.blit(rotated, draw_rect)

    def draw_game_over(self):
        self.draw_menu_background()

        panel_rect = pygame.Rect(0, 0, 700, 400)
        panel_rect.center = (WIDTH // 2, HEIGHT // 2)

        shadow = panel_rect.copy()
        shadow.x += 8
        shadow.y += 8
        pygame.draw.rect(self.screen, (0, 0, 0), shadow, border_radius=24)

        pygame.draw.rect(self.screen, (250, 255, 255), panel_rect, border_radius=24)
        pygame.draw.rect(self.screen, (45, 120, 170), panel_rect, 5, border_radius=24)

        title = self.title_font.render("GAME OVER", True, (230, 70, 70))
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, panel_rect.top + 80)))

        text = self.subtitle_font.render(self.game_over_reason, True, (35, 70, 90))
        self.screen.blit(text, text.get_rect(center=(WIDTH // 2, panel_rect.top + 150)))

        score_text = self.subtitle_font.render(f"Score: {self.score}", True, (245, 190, 60))
        self.screen.blit(score_text, score_text.get_rect(center=(WIDTH // 2, panel_rect.top + 200)))

        hint = self.small_font.render("Click restart to return to menu", True, (35, 70, 90))
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, panel_rect.top + 245)))

        self.restart_button.center = (WIDTH // 2, panel_rect.bottom - 85)
        cx, cy = self.restart_button.center

        pygame.draw.circle(self.screen, (255, 255, 255), (cx, cy), 30)
        pygame.draw.circle(self.screen, (45, 120, 170), (cx, cy), 30, 4)

        pygame.draw.arc(self.screen, (45, 120, 170), (cx - 15, cy - 15, 30, 30), 0.5, 5.5, 3)

        pygame.draw.polygon(self.screen, (45, 120, 170), [
            (cx + 10, cy - 12),
            (cx + 18, cy - 5),
            (cx + 8, cy - 4),
        ])

        label = self.small_font.render("Restart", True, (35, 70, 90))
        self.screen.blit(label, label.get_rect(center=(cx, cy + 45)))

    def draw_stage_win(self):
        self.draw_menu_background()

        panel_rect = pygame.Rect(0, 0, 740, 420)
        panel_rect.center = (WIDTH // 2, HEIGHT // 2)

        shadow = panel_rect.copy()
        shadow.x += 8
        shadow.y += 8
        pygame.draw.rect(self.screen, (0, 0, 0), shadow, border_radius=24)

        pygame.draw.rect(self.screen, (250, 255, 255), panel_rect, border_radius=24)
        pygame.draw.rect(self.screen, (45, 120, 170), panel_rect, 5, border_radius=24)

        if self.stage < self.max_stage:
            title_text = f"LEVEL {self.level} - STAGE {self.stage} COMPLETE!"
            action_text = "Click CONTINUE for next stage"
            button_text = "CONTINUE"
        elif self.level < self.max_level:
            title_text = f"LEVEL {self.level} COMPLETE!"
            action_text = f"Click CONTINUE to start Level {self.level + 1}"
            button_text = f"START LEVEL {self.level + 1}"
        else:
            title_text = "YOU COMPLETED THE GAME!"
            action_text = "Click MENU to return to menu"
            button_text = "MENU"

        title = self.button_font.render(title_text, True, (35, 70, 90))
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, panel_rect.top + 80)))

        text = self.subtitle_font.render("You passed all cars safely.", True, (35, 70, 90))
        self.screen.blit(text, text.get_rect(center=(WIDTH // 2, panel_rect.top + 150)))

        score_text = self.subtitle_font.render(f"Score: {self.score}", True, (245, 190, 60))
        self.screen.blit(score_text, score_text.get_rect(center=(WIDTH // 2, panel_rect.top + 200)))

        action_y = panel_rect.top + 245
        if self.level in [1, 2, 3] and self.time_bonus > 0:
            bonus_text = self.small_font.render(f"Time Bonus: +{self.time_bonus}", True, (70, 160, 90))
            self.screen.blit(bonus_text, bonus_text.get_rect(center=(WIDTH // 2, panel_rect.top + 232)))
            action_y = panel_rect.top + 270

        action = self.small_font.render(action_text, True, (35, 70, 90))
        self.screen.blit(action, action.get_rect(center=(WIDTH // 2, action_y)))

        self.continue_button.center = (WIDTH // 2, panel_rect.bottom - 80)
        self.draw_button(self.continue_button, button_text)