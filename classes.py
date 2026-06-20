class Ball:
    def __init__(self, hp, dmg, x, y, vx, vy, radius):
        self.hp = hp
        self.dmg = dmg
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.radius = radius
    def is_dead(self):
        return self.hp <= 0
    def take_damage(self, amount):
        self.hp -= amount
    def attack(self, other):
        other.take_damage(self.dmg)









