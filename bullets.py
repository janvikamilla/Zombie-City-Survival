import math

class Bullet:
    def __init__(self, x, y, target_x, target_y):
        self.x = x
        self.y = y

        dx = target_x - x
        dy = target_y - y

        distance = math.sqrt(dx * dx + dy * dy)

        if distance == 0:
            distance = 1

        self.dx = dx / distance * 12
        self.dy = dy / distance * 12

    def move(self):
        self.x += self.dx
        self.y += self.dy
