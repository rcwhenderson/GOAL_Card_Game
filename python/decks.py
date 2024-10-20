from all_cards import *

def create_aggro_WMH():
    deck = []
    #Wildlife
    for n in range(3):
        deck.append(Cool_Ant())
        deck.append(Howling())
        deck.append(Hungry_Vulture())
    for n in range(2):
        deck.append(Pack_Hyena())
        deck.append(Intimidation())
    for n in range(1):
        deck.append(Final_Charge())
        deck.append(Starving_Heya())
    #Monstruous
    for n in range(3):
        deck.append(Tenacious_Zombie())
        deck.append(Small_Sacrifice())
    for n in range(2):
        deck.append(Thin_Dirt())
    for n in range(1):
        deck.append(Dracola())
    #Historical
    for n in range(3):
        deck.append(Stinking_Neanderthal())
    for n in range(2):
        deck.append(Backstabbing())
    for n in range(1):
        deck.append(Nepolaon())
    return deck
aggro_WMH = create_aggro_WMH()

def create_mid_FMF():
    deck = []
    #Fantasy
    for n in range(3):
        deck.append(Bothered_Ogre())
        deck.append(Wizard_Apprentice())
        deck.append(Scared_Fairy())
    for n in range(2):
        deck.append(Sleeping_Dragon())
        deck.append(Witch_Glare())
    for n in range(1):
        deck.append(Magic_Mirror())
        deck.append(Mistic_Danse())
    #Monstruous
    for n in range(3):
        deck.append(Hungry_Vampire())
        deck.append(Two_Sided_Amalgam())
    for n in range(2):
        deck.append(Soul_Fog())
    for n in range(1):
        deck.append(Dracola())
    #Futuristic
    for n in range(3):
        deck.append(Acid_Blob())
        deck.append(Laser_Beam())
    return deck
mid_FMF = create_mid_FMF()