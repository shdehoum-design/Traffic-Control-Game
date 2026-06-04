from settings import STAGES

class StageManager:
    def __init__(self):
        self.stage = 1
        self.cars_passed = 0
        self.score = 0

    def get_settings(self):
        return STAGES[self.stage]

    def add_car_passed(self):
        self.cars_passed += 1
        self.score += 10

    def is_stage_complete(self):
        return self.cars_passed >= STAGES[self.stage]["target"]

    def next_stage(self):
        if self.stage < 3:
            self.stage += 1
            self.cars_passed = 0