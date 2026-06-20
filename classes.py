class Ball:
    def __init__(self, hp, dmg, x, y, vx, vy, radius, hits, angle, spin, last_hit, knife_length, last_damaged):
        self.hp = hp
        self.dmg = dmg
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.radius = radius
        self.hits = hits
        self.angle = angle
        self.spin = spin
        self.last_hit = last_hit
        self.knife_length = knife_length
        self.last_damaged = last_damaged
    def is_dead(self):
        return self.hp <= 0
    def take_damage(self, amount):
        self.hp -= amount
    def attack(self, other):
        other.take_damage(self.dmg)









