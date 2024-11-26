class Place:
    def __init__(self, name):
        self.name = name
        self.cards = []

    def __str__(self):
        return self.name

    def __len__(self):
        return len(self.cards)
    
    def __iter__(self):
        return self.cards.__iter__()
    
    def __getitem__(self, key):
        return self.cards[key]

