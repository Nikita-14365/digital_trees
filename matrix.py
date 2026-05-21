class Proposal:
    default = False
    def __init__(self, sender, coords, args, priority=0):
        #print("Proposal", sender, coords, args)
        self.voting = {}
        self.args = args
        self.sender = sender
        self.coords = coords
        self.priority = priority
        ...

    def vote(self, voter, verdict):
        #print("Proposal vote", voter, verdict)
        if voter is None:
            raise ValueError("voter can not be None!")
        if self.voting.get(voter, None) is None:
            self.voting[voter] = []
        self.voting[voter].append(verdict)
        ##print("voted", voter, verdict)

    def verdict(self):
        if self.voting.values():
            verdict = True
            for v in self.voting.values():
                verdict = verdict and v[-1]
            return verdict
        else:
            return self.default

    def __repr__(self):
        return f"Proposal(coords={self.coords}, args={self.args}, voting={self.voting})"

class Cell:
    def update(self):
        pass

    def proposal(self):
        pass

    def vote(self, proposals):
        pass

    def inference(self):
        pass

    def __repr__(self):
        return f"<{self.coords}>"

class Matrix:
    direct='u'
    k = 0.6
    s = 0.6
    h = 0.6
    def __init__(self, size, Cell):
        self.size = size
        f = lambda size: ([f(size[1:]) for i in range(size[0])] if len(size) != 0 else Cell())
        self.grid = f(size)
        for i in self:
            self[i].coords = i
            self[i].matrix=self

    def update(self):
        proposals = {}
        votes = {}
        for i in self:
            self[i].update()

        for i in self:
            ##print("!!!!!", self[i], self[i].proposal)
            proposal = self[i].proposal()
            for p in proposal:
                coords = p.coords
                for c in coords:
                    if proposals.get(c, None) is None:
                        proposals[c] = []
                    proposals[c].append(p)
        for n in range(10):
            ##print(proposals)
            for i in self:
                self[i].vote(proposals.get(i, []))
            ##print()

        for i in self:
            self[i].inference(proposals.get(i, []))

    def __iter__(self):
        return self.__iter(self.size)

    def __iter(self, size):
        size = size
        l = len(size)
        index = [0] * l
        while True:
            yield tuple(index)
            for i in range(-1, -l-1, -1):
                index[i] += 1
                if index[i] < size[i]:
                    break
                index[i] = 0
            else:
                break

    def __getitem__(self, slc):
        grid = self.grid
        #print(slc)
        slc = list(slc)
        slc.reverse()
        t = False
        #print(slc, len(grid), len(grid[0]))
        try:
            for i in slc:
                if t:
                    ...
                else:
                    grid = grid[i]
                t = type(i) == slice
        except IndexError:
            raise IndexError(slc, i)
        return grid

    def __getitem__(self, slc):
        if type(slc) in (int, slice):
            slc = [slc]
        else:
            slc = list(slc)

        if len(slc) != len(self.size):
            raise Exception

        def f(a, d, s):
            if d == 0:
                return a[s]
            return [f(sa, d-1, s) for sa in a]

        d = 0
        g = self.grid

        for s in slc:
            g = f(g, d, s)
            if type(s) == slice:
                d += 1

        return g
