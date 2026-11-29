import math
import random

class Zombie:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.health = 1
        self.speed = random.uniform(0.7, 1.3)

    def chase(self, player_x, player_y):
        dx = player_x - self.x
        dy = player_y - self.y

        distance = math.sqrt(dx * dx + dy * dy)

        if distance > 0:
            self.x += dx / distance * self.speed
            self.y += dy / distance * self.speed
