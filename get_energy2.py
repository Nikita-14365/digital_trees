def get_energy0(self):
    x = self.coords[0]
    power = 3
    for y in range(self.coords[1]):
        if self.matrix[x, y].bot is None:
            power += 1
        else:
            power -= 1
        power = max(0, min(power, 3))

    #print(self.matrix.h)
    return (self.matrix.h + self.matrix.s*self.layer + self.matrix.e*self.layer**2) * power

def get_energy1(self):
    x = self.coords[0]
    power = 3
    level = self.matrix.level
   # print(self, type(self), self.layer)
    for y in range(self.coords[1]):
        if self.matrix[x, y].bot is None:
            power += 1
        else:
            power -= 1
            level -= 1
        power = max(0, min(power, 3))
        #print(x, y, power, layer)
        if level <= 0:
            return 0

    return level * power

def get_energy2(self):
    max_light = 3
    #light_add = 1
    light_add = 1.2
    light = 3
    x = self.coords[0]
    for y in range(self.coords[1]):
        if self.matrix[x, y].bot is None:
            #light += light_add * (max_light - light)
            light *= light_add
        else:
            light *= 1 - self.matrix[x, y].bot.opacity

    return light

def get_energy3(self):
    x = self.coords[0]
    power = self.max_power
    layer = self.max_layer
    for y in range(self.coords[1]):
        if self.matrix[x, y].bot is None:
            power += self.add_power
        else:
            power -= self.sub_power
            layer -= self.sub_layer
        power = max(0, min(power, self.max_power))
        #if layer
