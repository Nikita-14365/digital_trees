from copy import deepcopy
import matrix as matrix
from random import random, randint, choice
from copy import deepcopy
#from get_energy import f1 as energy, f1_p as energy_proposal, f1_v as energy_vote, f1_i as energy_inference
from get_energy2 import get_energy1# as get_energy1
import weakref


class Tree:
    def __init__(self, energy, age):
        self.energy = energy
        self.age = age
        self.bots = set()

    def add(self, bot):
        self.bots.add(bot)

    def rm(self, bot):
        try:
            self.bots.remove(bot)
        except ValueError:
            pass

    @property
    def sprouts(self):
        #return len(tuple(filter(lambda bot: bot.type == "sprout", self.bots)))
        r = 0
        for bot in self.bots:
            if bot.type == "sprout":
                r += 1
        return r

class Bot:
    falling = False
    k = 1
    eaten = 10
    interface = None
    energy = 0
    
    def __init__(self, DNA, gene=0, tree=None, age=0, color=None, interface=None):
        self.cell = None
        self.cells = []
        self.interface = interface
        #self.color = "red" if random() < 0.5 else "blue"
        self.color = "#98FB98"
        if color is None:
            self.color = byte_to_hex(randint(130, 200), randint(130, 200), randint(130, 200))
        else:
            self.color = color
        self.DNA = deepcopy(DNA)
        self.gene=gene
        self.type = "sprout"
        self.age = age
        if tree is None:
            #self.tree = Tree(100, self.age+30)
            raise Exception
        else:
            self.tree = tree
        #self.tree.add(weakref.ref(self)())

    @property
    def level(self):
        return self.interface.matrix.level

    @property
    def sprout_energy(self):
        return self.interface.matrix.sprout_energy

    @property
    def wood_energy(self):
        return self.interface.matrix.wood_energy

    @property
    def seed_energy(self):
        return self.interface.matrix.seed_energy

    def update(self, interface):
        self.interface = interface
        #print(self.age - self.tree.age, self.tree.energy)
        if self.age - self.tree.age <= 0 or self.tree.energy <= 0:
            if self.type == "sprout":
                #self.tree = Tree(100, self.age)
                raise Exception
                self.tree.add(self)
                self.falling = True
            else:
                return [matrix.Proposal(self, [interface.coords], {"type": "remove", "from": interface.coords, "bot": self})]
        self.age += 1
        coords = list(interface.coords)
        direct = interface.matrix.direct
        if coords[0] > 0 if direct == 'l' else coords[0] < 9 if direct == 'r' else coords[1] > 0 if direct == 'u' else coords[1] < 9 if direct == 'd' else False:
            if direct == 'r':
                coords[0] +=1
            elif direct == 'l':
                coords[0] -=1
            elif direct == 'd':
                coords[1] +=1
            elif direct =='u':
                coords[1] -=1
            to = coords
            return [matrix.Proposal(self, [interface.coords, tuple(to)], {"type": "move", "from": interface.coords, "to": tuple(to), "bot": self})]
        else:
            return []

    def update(self, interface):
        direct = choice(['u', 'd', 'l', 'r'])
        coords = list(interface.coords)
        ##print("choice", direct, coords)
        if direct == 'r' and coords[0] < 9:
            coords[0] +=1
        elif direct == 'l' and coords[0] > 0:
            coords[0] -=1
        elif direct == 'd' and coords[1] < 9:
            coords[1] +=1
        elif direct =='u' and coords[1] > 0:
            coords[1] -=1
        to = coords
        return [matrix.Proposal(self, [interface.coords, tuple(to)], {"type": "move", "from": interface.coords, "to": tuple(to), "bot": self})]

    def update(self, interface):
        #print(self.age, self.tree.age, self.tree.energy)
        #print(self.tree.energy, self.tree.age - self.age)
        self.interface = interface
        if self.tree.age - self.age <= 0 or self.tree.energy <= 0:
            #print("die")
            if self.type == "sprout" and self.tree.energy > 0:
                print("\n\ntree!", self.tree.energy, self.tree.sprouts, self.tree.energy / self.tree.sprouts, len(self.tree.bots), self.DNA)
                print()
                print()
                self.tree = Tree(min(1_000_000, self.tree.energy / self.tree.sprouts), self.age+30)
                self.tree.add(self)
                if random() < self.interface.matrix.random:
                    #print("MUTATION!")
                    new_DNA = self.mutate_DNA(self.DNA)
                    #print(*self.DNA, sep='\n', end='\n\n')
                    if new_DNA != self.DNA:
                        self.DNA = new_DNA
                        self.color = byte_to_hex(randint(130, 200), randint(130, 200), randint(130, 200))
                self.gene = 0
                self.falling = True
                self.type = "seed"
            else:
                #print("die!")
                return [matrix.Proposal(self, [interface.coords], {"type": "remove", "from": interface.coords, "bot": self})]

        if not self.falling:# or True:
            self.age += 1
        #if self.type == "sprout":
        #   en = self.sprout_energy
        #elif self.type == "wood":
        #    en = self.wood_energy
        #elif self.type == "seed":
        #    en = self.seed_energy
        #energy = self.get_energy(interface)*3 - (45 if self.type == "sprout" else 35)
        #energy = self.get_energy(interface) - en
        energy = self.get_energy(interface)
        #print(self.get_energy(interface), self.k, 10 if self.type == "sprout" else 5, energy, self.interface.matrix.size[1] - self.interface.coords[1] - 1)
        #print(energy)
        self.energy += energy
        self.tree.energy += energy
        #print("sprout!")
        #DNA: [gene, gene, gene...]
        #gene: [gene_left, gene_up, gene_down, gene_right]
        try:
            l, u, d, r = self.DNA[self.gene]
        except IndexError:
            #raise Exception(len(self.DNA), self.gene)
            l = u = d = r = -1
        except TypeError:
            raise Exception(self.DNA[self.gene], self.gene)
        c=0
        for i in l, u, d, r:
            if 0 <= i < len(self.DNA):
                c += 1
        p=[]
        #print(self.falling)
        size = interface.matrix.size
        if self.type == "sprout" and not self.falling and self.energy >= 5*c and self.tree.energy >= 5*c:
            self.tree.energy -= 5*c
            if l >= 0:
                to = (interface.coords[0]-1)%size[0], interface.coords[1]
                bot = Bot(self.DNA, l, self.tree, self.age, self.color)
                p.append(matrix.Proposal(self, [interface.coords, to], {"type": "put", "to": to, "bot": bot}))
            if u >= 0:
                to = interface.coords[0]%size[0], (interface.coords[1]-1)
                bot = Bot(self.DNA, u, self.tree, self.age, self.color)
                p.append(matrix.Proposal(self, [interface.coords, to], {"type": "put", "to": to, "bot": bot}))
            if d >= 0:
                to = interface.coords[0]%size[0], (interface.coords[1]+1)
                bot = Bot(self.DNA, d, self.tree, self.age, self.color)
                p.append(matrix.Proposal(self, [interface.coords, to], {"type": "put", "to": to, "bot": bot}))
            if r >= 0:
                to = (interface.coords[0]+1)%size[0], interface.coords[1]
                bot = Bot(self.DNA, r, self.tree, self.age, self.color)
                p.append(matrix.Proposal(self, [interface.coords, to], {"type": "put", "to": to, "bot": bot}))
            self.type = "wood"
            #self.color = "green"
            r, g, b = hex_to_byte(self.color)
            r -= 80
            g -= 80
            b -= 80
            self.color = byte_to_hex(r, g, b)
            return p
        elif self.type == "seed" and self.falling:
            ##print(interface.matrix.sizes)
            if interface.coords[1] < interface.matrix.size[1]-1:
                to = interface.coords[0], interface.coords[1]+1
                return [matrix.Proposal(self, [interface.coords, to], {"type": "move", "from": interface.coords,
                                                                       "to": to, "bot": self})]
            else:
                #raise Exception
                self.falling = False
                self.type = "sprout"
                return []
        else:
            #if self.type == "sprout" and interface.coords[1] == interface.matrix.size[1]-1:
                #print(self.tree.age - self.age, self.energy, self.tree.energy, self.falling)
            if self.tree.age - self.age < 0:
                raise Exception
            return []

    def get_energy(self, interface):
        #p = interface.coords[0], interfface.coords[1]-1
        #if p[1] == 0:
        #    e = 3
        #else:
        #    e = interface.matrix[p].energy
        p = interface.coords[0], interface.coords[1]-1
        c = interface.matrix[p]
        if p[1] == -1:
            self.energy = 3
        elif c.energy is None:
            c.get_energy()# - {"sprout": self.sprout_energy, "wood": self.wood_energy, "seed": self.seed_energy}[self.type]

    @property
    def k(self):
        return self.interface.key

    def get_energy(self, interface):
        #return (interface.layer * interface.key)#*self.k
        #return interface.get_energy() - ()
        #return interface.get_energy()
        return (0 if self.type == "seed" else interface.get_energy()) - {"sprout": self.sprout_energy, "wood": self.wood_energy, "seed": self.seed_energy}[self.type]

    def mutate_DNA(self, DNA):
        DNA = deepcopy(DNA)
        if random() < 0.3:
            DNA = self.append_gene(DNA)
        if random() < 0.3:
            DNA = self.pop_gene(DNA)
        if random() < 0.3:
            DNA = self.change_gene(DNA)
        for i in DNA:
            if type(i) is int:
                raise Exception
        return DNA

    def mutate_DNA(self, DNA):
        #DNA = deepcopy(DNA)
        DNA = [gene.copy() for gene in DNA]
        DNA = self.change_gene(DNA)
        return DNA

    def append_gene(self, DNA):
        DNA = deepcopy(DNA)
        l = len(DNA)
        DNA = DNA + [[randint(-l, l-1), randint(-l, l-1), randint(-l, l-1), randint(-l, l-1)]]
        for i in DNA:
            if type(i) is int:
                raise Exception("append")
        return DNA

    def pop_gene(self, DNA):
        DNA = deepcopy(DNA)
        DNA = DNA[:-1]
        for i in DNA:
            if type(i) is int:
                raise Exception("pop")
        return DNA

    def change_gene(self, DNA):
        #DNA = DNA.copy()
        #DNA = list(DNA)
        try:
            for gene in DNA:
                if type(gene) is int:
                    raise Exception("change")
                if random() < 0.25 or True:
                    if random() < 0.5:
                        gene[0] = randint(-1, len(DNA)-1)
                    if random() < 0.5:
                        gene[1] = randint(-1, len(DNA)-1)
                    if random() < 0.5:
                        gene[2] = randint(-1, len(DNA)-1)
                    if random() < 0.5:
                        gene[3] = randint(-1, len(DNA)-1)
        except TypeError:
            raise Exception(gene)
        return DNA

    def __del__(self):
        print("del", len(self.tree.bots))
        try:
            self.tree.rm(self)
        except ValueError:
            pass
        print(len(self.tree.bots))

class Cell(matrix.Cell):
    bot = None
    #shift = 10
    #step = 0.7
    key = None
    calced = False

    get_energy = get_energy1
    opacity = 0.5
    #get_energy_proposal = energy_proposal
    #get_energy_vote = energy_vote
    #get_energy_inference = energy_inference

    @property
    def step(self):
        return self.matrix.s

    @property
    def shift(self):
        return self.matrix.h

    @property
    def exp(self):
        return self.matrix.e

    def update(self):
        #self.callback = []
        #self.new_proposals = []
        #self.voted = False
        self.calc_key()
        
        if self.bot is not None:
            ##print("BBB")
            self.proposals = self.bot.update(self)
            ##print(self.proposals)
        else:
            self.proposals = []
        #self.proposals = self.get_energy_proposal(self.proposals)

    def proposal(self):
        coords = list(self.coords)
        if direct == 'r':
            coords[0] +=1
            coords[0] %=self.matrix.size[0]
        elif direct == 'l':
            coords[0] -=1
            coords[0] %=self.matrix.size[0]
        elif direct == 'd':
            coords[1] +=1
            coords[1] %=self.matrix.size[1]
        elif direct =='u':
            coords[1] -=1
            coords[1] %=self.matrix.size[1]
        #print(coords)
        self.new_coords = tuple(coords)
        if self.bot is not None and (coords[0] > 0 if direct == 'l' else coords[0] < 9 if direct == 'r' else coords[1] > 0 if direct == 'u' else coords[1] < 9 if direct == 'd' else False):
            #p = matrix.Proposal(self, world[coords], self.new_coords, {"type": "move", "bot": self.bot})
            #self.proposals = [p]
            ##print(self.coords, self.new_coords, self.bot)
            p = matrix.Proposal(self, [self.coords, self.new_coords], {"type": "move", "bot": self.bot, "from": self.coords, "to": self.new_coords})
            return [p] + self.get_energy_proposal()
        self.proposals = []
        return []

    def proposal(self):
        ##print("proposal:", self.proposals)
        self.key = None
        return self.proposals
    
    def vote(self, proposals):
        ##print("vote", proposals)
        free = False
        poped = False
        if self.bot is None:
            free = True
        else:
            for proposal in proposals:
                if proposal.args.get("type") in ("move", "remove") and proposal.args.get("from") == self.coords\
                        and proposal.args.get("to") != self.coords and \
                        proposal.args.get("bot") is self.bot and proposal.verdict():
                    free = True
                    break
        for proposal in proposals:
            if proposal.args.get("type") == "move":
                if proposal.args.get("from") == self.coords:
                    if proposal.args.get("bot") is self.bot and self.bot is not None and not poped:
                        proposal.vote(self, True)
                        poped = True
                    else:
                        proposal.vote(self, False)
                if proposal.args.get("to") == self.coords:
                    proposal.vote(self, free)
                    free = False

            if proposal.args.get("type") == "put":
                if proposal.args.get("to") == self.coords:
                    proposal.vote(self, free)
                    free = False

            if proposal.args.get("type") == "remove":
                if proposal.args.get("from") == self.coords and proposal.args.get("bot") is self.bot and not poped:
                    proposal.vote(self, True)
                    poped = True
        #self.get_energy_vote(proposals)

    def inference(self, proposals):
        if self.bot is None:
            bots = []
        else:
            bots = [self.bot]
        for proposal in proposals:
            if proposal.args.get("type") == "move":
                if proposal.args.get("to") == self.coords and proposal.verdict():
                    bots.append(proposal.args["bot"])
                    ##print("append", proposal.args["bot"])
        for proposal in proposals:
            if proposal.args.get("type") == "move":
                if proposal.args.get("from") == self.coords and proposal.verdict():
                    bots.remove(proposal.args["bot"])
                    ##print("remove", proposal.args["bot"])

        for proposal in proposals:
            if proposal.args.get("type") == "put":
                if proposal.args.get("to") == self.coords and proposal.verdict():
                    bots.append(proposal.args["bot"])

        for proposal in proposals:
            if proposal.args.get("type") == "remove":
                if proposal.args.get("from") == self.coords and proposal.verdict():
                    bots.remove(proposal.args.get("bot"))

        #self.get_energy_inference(proposals)
        if len(bots) == 0:
            self.bot = None
        elif len(bots) == 1:
            self.bot = bots[0]
            self.bot.interface = self
            self.bot.tree.add(self.bot)
        else:
            raise Exception(bots)
        self.calced = False

    def inference2(self, proposals):
        ##print("AAA", proposals)
        proposals = list(proposals)
        proposals.sort(key=lambda item: item.priority, reverse=True)
        for proposal in proposals:
            ##print("AAA", proposal.verdict())
            if proposal.verdict() and proposal.args.get("bot") is not None:
                if proposal.args.get("type") == "move" and proposal.args.get("from") == self.coords:
                    self.bot = None
                if proposal.args.get("type") == "move" and proposal.args.get("to") == self.coords:
                    self.bot = proposal.args.get("bot")
                if proposal.args.get("type") == "put" and proposal.args.get("to") == self.coords:
                    self.bot = proposal.args.get("bot")
                    #print("put")

    def postupdate(self):
        p = self.coords[0], self.coords[1]-1
        if p[1] == -1:
            self.key

    def calc_key(self):
        if self.calced:
            return
        p = self.coords[0], self.coords[1]-1
        if p[1] == -1:
            self.key = 3
            self.calced = True
            return
        elif not self.matrix[p].calced:
            self.matrix[p].calc_key()
        self.key = max(min(3, self.matrix[p].key + (+1 if self.matrix[p].bot is None else -1)), 0)
        self.calced = True

    #@property
    #def layer(self):
    #    l = self.matrix.size[1] - self.coords[1] - 1
    #    return self.shift + self.step*l + self.exp*l**2

def byte_to_hex(r, g, b):
    #print(r, g, b)
    #print(hex(r), hex(g), hex(b))
    r = ('0'+(hex(r)[2:]))[-2:]
    g = ('0'+(hex(g)[2:]))[-2:]
    b = ('0'+(hex(b)[2:]))[-2:]
    #print("byte_to_hex", r, g, b)
    return f"#{r}{g}{b}"

def hex_to_byte(h):
    r = int(h[1:3], 16)
    g = int(h[3:5], 16)
    b = int(h[5:7], 16)
    return r, g, b
