class Player:
    def __init__(self):
        self.x = 450
        self.y = 300
        self.health = 100
        self.speed = 5

    def move(self, dx, dy):
        self.x += dx * self.speed
        self.y += dy * self.speed

    def take_damage(self, damage):
        self.health -= damage

        if self.health < 0:
            self.health = 0
