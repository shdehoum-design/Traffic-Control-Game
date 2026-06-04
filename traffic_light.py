class TrafficLight:
    def __init__(self):
        self.state = "horizontal_green"
        self.timer = 0

    def switch(self):
        if self.state == "horizontal_green":
            self.state = "horizontal_yellow"
            self.timer = 30

        elif self.state == "vertical_green":
            self.state = "vertical_yellow"
            self.timer = 30

    def update(self):
        if "yellow" in self.state:
            self.timer -= 1
            if self.timer <= 0:
                if self.state == "horizontal_yellow":
                    self.state = "vertical_green"
                else:
                    self.state = "horizontal_green"

    def is_green(self, direction):
        if direction in ["left", "right"]:
            return self.state == "horizontal_green"
        else:
            return self.state == "vertical_green"