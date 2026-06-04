class StageManager:
    """Stores level/stage difficulty settings."""

    LEVEL_CONFIGS = {
        1: {
            1: {"target_cars": 10, "spawn_rate": 55, "car_speed": 5.0, "stage_time_limit": 30, "spawn_order": ["right", "down", "left", "up"]},
            2: {"target_cars": 14, "spawn_rate": 40, "car_speed": 4.0, "stage_time_limit": 20, "spawn_order": ["right", "down", "left", "up"]},
            3: {"target_cars": 18, "spawn_rate": 30, "car_speed": 3.5, "stage_time_limit": 20, "spawn_order": ["right", "down", "left", "up"]},
        },
        2: {
            1: {"target_cars": 9, "spawn_rate": 45, "car_speed": 5.5, "stage_time_limit": 30, "spawn_order": ["right", "up", "left", "down"]},
            2: {"target_cars": 12, "spawn_rate": 38, "car_speed": 6.0, "stage_time_limit": 30, "spawn_order": ["right", "up", "left", "down"]},
            3: {"target_cars": 15, "spawn_rate": 25, "car_speed": 6.5, "stage_time_limit": 30, "spawn_order": ["right", "up", "left", "down"]},
        },
        3: {
            1: {"target_cars": 8, "spawn_rate": 90, "car_speed": 5.5, "stage_time_limit": 30, "spawn_order": ["down", "up"]},
            2: {"target_cars": 10, "spawn_rate": 65, "car_speed": 5.8, "stage_time_limit": 25, "spawn_order": ["down", "up"]},
            3: {"target_cars": 12, "spawn_rate": 45, "car_speed": 6.2, "stage_time_limit": 25, "spawn_order": ["down", "up"]},
        },
    }

    def get_stage_config(self, level, stage):
        return self.LEVEL_CONFIGS[level][stage]
