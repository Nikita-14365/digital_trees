import tkinter as tk
from copy import deepcopy
import matrix2 as matrix
from cell import *
from random import random, randint
import math


colors = False
energys = False
energys2 = True

mode = "1"

class CellView:
    def __init__(self, cell, canvas, x, y, width, height, borderx, bordery):
        self.canvas = canvas
        self.cell = cell
        self.x, self.y = x, y
        self.width, self.height = width, height
        self.borderx, self.bordery = borderx, bordery
        self.shape_id = canvas.create_rectangle(x + cell.coords[0]*width + borderx, y + cell.coords[1]*height + bordery,
                                                x + (cell.coords[0]+1)*width - borderx, y + (cell.coords[1]+1)*height - bordery)

    def update(self, interface):
        if self.cell.bot is not None:
            self.canvas.itemconfig(self.shape_id, width=1)
            v = var.get()
            if v == "1":
                self.canvas.itemconfig(self.shape_id, fill=self.cell.bot.color)
            elif v == "3":
                self.cell.calc_key()
                #g = 32
                #e = self.cell.bot.get_energy(self.cell) - (10 if self.cell.bot.type == "sprout" else 5)
                #if e > 0:
                #    r = int(e*5) + 32
                #    b = 0
                #else:
                #    b = int(e*5) + 32
                #    r = 0
                #self.canvas.itemconfig(self.shape_id, fill=byte_to_hex(int(self.cell.bot.get_energy(self.cell))*5, 0, int(255-self.cell.bot.get_energy(self.cell))*5))
                #print(self)
                #print(self.cell)
                #print(self.cell.get_energy)
                e = self.cell.get_energy() * 5
                e = 2*(255-64) / (1 + math.exp(-e*0.01628)) - (255-64)
                self.canvas.itemconfig(self.shape_id, fill=byte_to_hex(int(e), 64, 191-int(e)))
            elif v == "2":
                self.cell.calc_key()
                g = 64
                #e = self.cell.bot.get_energy(self.cell) - (15 if self.cell.bot.type == "sprout" else 10)
                #e = self.cell.get_energy()*3 - (45 if self.cell.bot.type == "sprout" else 35)
                #e*=0.5
                e = self.cell.bot.get_energy(self.cell) * 5
                e = 2*(255-64) / (1 + math.exp(-e*0.01628)) - (255-64)
                if e > 0:
                    r = 64 + int(e)
                    b = 64
                else:
                    b = 64 + int(-e)
                    r = 64
                #print(e)
                self.canvas.itemconfig(self.shape_id, fill=byte_to_hex(r, g, b))
            elif v == "4":
                e = self.cell.bot.energy
                e = 2*255 / (1 + math.exp(-e*0.01628)) - 255
                r = 64
                g = max(0, int(e))
                b = 64
                self.canvas.itemconfig(self.shape_id, fill=byte_to_hex(r, g, b))
        else:
            self.cell.calc_key()
            if self.cell.key is None:
                self.canvas.itemconfig(self.shape_id, fill="#000000")
            else:
                v = bg.get()
                if v == "3":
                    self.canvas.itemconfig(self.shape_id, fill="black", width=0)
                else:
                    #self.canvas.itemconfig(self.shape_id, fill=byte_to_hex(int(self.cell.layer * self.cell.key), int(self.cell.layer * self.cell.key), 0))
                    #print(self)
                    #print(self.cell)
                    #print(self.cell.get_energy)
                    e = self.cell.get_energy()
                    #print("e", e)
                    e = 2*255 / (1 + math.exp(-e*0.01628)) - 255
                    #print("ee", e)
                    if v == "1":
                        self.canvas.itemconfig(self.shape_id, fill=byte_to_hex(int(e), int(e), 0), width=0)
                    elif v == "2":
                        self.canvas.itemconfig(self.shape_id, fill=byte_to_hex(0, int(e), int(e)), width=0)


class WorldView:
    def __init__(self, Cell, width, height, args=lambda i, j: (), kwargs=lambda i, j: {}):
        self.width = width
        self.height = height
        self.grid = [[Cell(*args(i, j), **kwargs(i, j)) for i in range(width)] for j in range(height)]

    def get(self, i, j):
        return self.grid[j][i]

    def set(self, i, j, cell):
        self.grid[j][i] = cell

    def update(self):
        #grid = deepcopy(self.grid)
        for row in self.grid:
            for cell in row:
                cell.update(self)

def click(event):
    sx = worldview.grid[0][0].x
    sy = worldview.grid[0][0].y
    wd = worldview.grid[0][0].width
    hg = worldview.grid[0][0].height
    bx = worldview.grid[0][0].borderx
    by = worldview.grid[0][0].bordery

    x = (event.x - sx) // (wd + bx)
    y = (event.y - sy) // (hg + by)
    #print("!!!", x, y, worldview.width, worldview.height, x<0)# or x>= worldview.width or y < 0 or worldview.height)
    #print("!")

    if 0 <= x < world.size[0] and 0 <= y < world.size[1]:
        cell = world[x, y]
        print("!!", cell)
        if cell.bot is not None:
            energy_label["text"] = f"cell energy: {cell.get_energy()}; bot energy: {cell.bot.get_energy(cell)}; bot type: {cell.bot.type}; tree energy: {cell.bot.tree.energy}; sprouts: {cell.bot.tree.sprouts}"
            #tree_energy_label["text"] = f"tree energy: {cell.bot.tree.energy}"
#            tree_energy_label["text"] = "HHH"
        else:
            energy_label["text"] = "."
            #tree_energy_label["text"] = "."
    else:
        energy_label["text"] = "-"
        #tree_energy_label["text"] = "-"

root = tk.Tk()
direct = "u"
root.bind("<Escape>", lambda x: root.destroy())
#root.bind("<space>", lambda x: (world.update(), worldview.update()))
f = lambda: [world.update() if run else None, worldview.update(), root.after(1, f)]
root.bind("<Up>", lambda x: exec("global direct; direct = 'u'"))
root.bind("<Down>", lambda x: exec("global direct; direct = 'd'"))
root.bind("<Right>", lambda x: exec("global direct; direct = 'r'"))
root.bind("<Left>", lambda x: exec("global direct; direct = 'l'"))
root.bind("<Up>", lambda x: exec("world.direct = 'u'"))
root.bind("<Down>", lambda x: exec("world.direct = 'd'"))
root.bind("<Right>", lambda x: exec("world.direct = 'r'"))
root.bind("<Left>", lambda x: exec("world.direct = 'l'"))
canvas = tk.Canvas(root, width=2000, height=220)
#canvas.pack()
canvas.grid(row=0, column=0, columnspan=10)
world = matrix.Matrix([250, 30], Cell)
world.e=1
world.random = 0.3
worldview = WorldView(CellView, 30, 250, lambda i, j: (world[j, i], canvas, 3, 3, 7, 7, 0, 0))
#scale_e = tk.Scale(root, from_=1.0, to=0.0, length=500, tickinterval=0.01, resolution=0.01, label="exponente")
#scale_s = tk.Scale(root, from_=1.0, to=0.0, length=500, tickinterval=0.01, resolution=0.01, label="step")
scale_l = tk.Scale(root, from_=15.0, to=0.0, length=500, tickinterval=0.1, resolution=0.1, label="level")
scale_s = tk.Scale(root, from_=30.0, to=0.0, length=500, tickinterval=0.1, resolution=0.1, label="sprout")
scale_w = tk.Scale(root, from_=30.0, to=0.0, length=500, tickinterval=0.1, resolution=0.1, label="wood")
scale_d = tk.Scale(root, from_=30.0, to=0.0, length=500, tickinterval=0.1, resolution=0.1, label="seed")
scale_r = tk.Scale(root, from_=1.0, to=0.0, length=500, tickinterval=0.01, resolution=0.01, label="mutation rate")

energy_label = tk.Label(root, text="-", width=100, anchor="w")
var = tk.StringVar(root, "1")
bg = tk.StringVar(root, "1")
t = {"режим отображение натуральных цветов": "1",
     "режим отображения разхода энергии": "2",
     "режим отображения получения солнечного света": "3",
     "режит отображения объёма энергии": "4"}
i = 0
for k, v in t.items():
    tk.Radiobutton(root, text=k, variable=var, value=v, anchor="w").grid(row=5+i, column=5, stick="w")
    i += 1

tk.Radiobutton(root, text="жёлтый цвет фона", variable=bg, value="1", anchor="w").grid(row=9, column=5, stick="w")
tk.Radiobutton(root, text="голубой цвет фона", variable=bg, value="2", anchor="w").grid(row=10, column=5, stick="w")
tk.Radiobutton(root, text="чёрный цвет фона", variable=bg, value="3", anchor="w").grid(row=11, column=5, stick="w")
#tree_energy_label = tk.Label(root, text="-")
#scale_s = tk.Scale(root, from_=0.1, to=1.0, length=200, tickinterval=0.1, resolution=0.01)
#scale_e["command"] = lambda x: exec("world.e=scale_e.get()")#; update_labels()")
#scale_s["command"] = lambda x: exec("world.s=scale_s.get()")#; update_labels()")
scale_l["command"] = lambda x: exec("world.level=scale_l.get(); print('level updated')")#; update_labels()")
scale_s["command"] = lambda x: exec("world.sprout_energy=scale_s.get()")
scale_w["command"] = lambda x: exec("world.wood_energy=scale_w.get()")
scale_d["command"] = lambda x: exec("world.seed_energy=scale_d.get()")
scale_r["command"] = lambda x: exec("world.random=scale_r.get()")
#scale_k.pack()
#scale_s.pack()
#scale_h.pack()
scale_l.grid(row=1, column=0, rowspan=30)
scale_s.grid(row=1, column=1, rowspan=30)
scale_w.grid(row=1, column=2, rowspan=30)
scale_d.grid(row=1, column=3, rowspan=30)
scale_r.grid(row=1, column=4, rowspan=30)
energy_label.grid(row=2, column=5, stick="w")#, columnspan=7)
#tree_energy_label.grid(row=3, column=5)
canvas.bind("<Button-1>", click)
world.level = 10
#world.sprout_energy = 25
#print("before")
scale_l.set(10)
scale_s.set(25)
scale_w.set(20)
scale_d.set(5)
scale_r.set(0.3)
print("after")
#exit(0)

labels3 = []
labels2 = []
labels1 = []

#for i in range(30):
#    labels3.append(tk.Label(root, text="0", width=20))
#    labels2.append(tk.Label(root, text="0", width=20))
#    labels1.append(tk.Label(root, text="0", width=20))
#    labels3[-1].grid(row=30-i, column=0)
#    labels2[-1].grid(row=30-i, column=1)
#    labels1[-1].grid(row=30-i, column=2)

#def update_labels():
#    for l1, l2, l3, i in zip(labels1, labels2, labels3, range(len(labels3))):
#        t = world.h + world.s*i + world.e*i**2
#        l3["text"] = f"{t*3:0<17}"
#        l2["text"] = f"{t*2:0<17}"
#        l1["text"] = f"{t:0<17}"

#update_labels()

run = False

button = tk.Button(root, text="start/stop", command=lambda: exec("global run; run = not run"))
#button.pack()
button.grid(row=1, column=5, stick="w")#, columnspan=7)


#def random_DNA():
#    return [[randint(-1, 9) for j in range(4)] for i in range(randint(1, 10))]
def random_DNA():
    return [[randint(-1, 31) for j in range(4)] for i in range(16)]

#world.grid[0][0].bots.append(Bot())
#world.grid[0][0].bots[-1].cells.append(world.grid[0][0])
#world.grid[2][0].bots.append(Bot())
#world.grid[2][0].bots[-1].cells.append(world.grid[2][0])
#world.grid[9][0].bots.append(Bot())
#world.grid[9][0].bots[-1].cells.append(world.grid[9][0])
#world.grid[8][1].bots.append(Bot())
#world.grid[8][1].bots[-1].cells.append(world.grid[8][1])
DNA = [[1, -1, -1, 3], [-1, 2, -1, -1], [1, -1, -1, -1], [-1, 4, -1, -1], [-1, -1, -1, 3]]
#DNA2= [[0, 26, 13, 9], [11, 26, 20, 12], [1, 9, 9, 30], [20, 2, 20, 10], [17, 13, 24, -1], [15, 14, 12, 4], [15, 5, 21, 17], [17, 28, 20, 2], [0, 13, 17, 26], [28, 29, 17, 10], [9, 9, 5, 11], [31, 6, -1, 26], [18, 28, 30, 25], [16, 15, 23, -1], [14, 8, 9, 17], [5, 7, 18, 4]]
#DNAs = [random_DNA() for n in range(10)]
#world[0, 0].bot = Bot(DNA)
#world[0, 1].bot = Bot(DNA)
#world[0, 9].bot = Bot(DNA)
#world[1, 8].bot = Bot(DNA)
##print(world.grid[9][0].bots)

#world[15, 29].bot = Bot(DNA)
#world[15, 29].bot = Bot(DNA2, 0, Tree(100, 30))
#world[15, 29].bot.interface = world[15, 29]

for i in range(25, 225, 25):
    world[i, 29].bot = Bot(random_DNA(), 0, Tree(1000, 30))
    world[i, 29].bot.interface = world[i, 29]

worldview.update()

if __name__ == "__main__":
    f()
    root.mainloop()
