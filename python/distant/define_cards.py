from card_classes import Player, Gear, Tactic
from tools import *

dict_wildlife = {}
dict_historical = {}
dict_fantasy = {}
dict_futuristic = {}
dict_monstrous = {}

# Cards that only exist by being summoned or created by another card: they can't be put in a deck
TOKENS = {"Ant", "Hyena", "Hound", "Locust", "Mother Orca", "Snake", "Musketeer", "Huge Knight",
          "Wooden Chest", "Robot", "Alien", "Other Side", "Goblin", "Average Zombie", "Limping Zombie"}

def target_in(*places, legal=lambda card: True):
    """legal_target of a tactic that needs a card accepted by `legal` in one of these places."""
    return lambda itself: any(legal(card) for place in places for card in itself.Game.dict_players_places[itself.owner][place])

def target_on_both_fields(itself):
    return target_in("Friendly Field")(itself) and target_in("Opposing Field")(itself)

def can_be_moved(card):
    """Whether an effect can change the position of this player."""
    stuck = key.stuck_attack if card.position == pos.attack else key.stuck_defense
    return stuck not in card.all_keywords()

def is_attacking(card):
    return card.position == pos.attack

def has_defense(card):
    return card.defense > 0

def wears_gear(card):
    return card.gear != None

def costs_2_or_less(card):
    return card.cost <= 2

def sketchy_miracle_target(itself):
    # Its effect only counts the thinking left once Sketchy Miracle is paid
    thinking_left = itself.Game.thinking[itself.owner][0] - itself.cost
    return target_in("Friendly Hospital", legal=lambda card: card.cost <= thinking_left)(itself)

############################################################################################
# WILDLIFE
############################################################################################

# PLAYERS ##################################################################################

def effect_cool_ant(step_given, itself):
    if step_given == step.entrance:
        itself.Game.summon(itself.owner, Ant(), position=pos.attack)
    check_keywords(step_given, itself)
def Cool_Ant():
    return Player(ID.wildlife, "Cool Ant", rare.substitute, 1, 1, 0, "Entrance: Summon a 1;0 Ant (ATK)", effect_cool_ant, [])

def effect_ant(step_given, itself):
    check_keywords(step_given, itself)
def Ant():
    return Player(ID.wildlife, "Ant", rare.substitute, 1, 1, 0, "", effect_ant, [])

def effect_wild_boar(step_given, itself):
    if step_given == step.end_round:
        itself.give_stats(1, 0)
    check_keywords(step_given, itself)
def Wild_Boar():
    return Player(ID.wildlife, "Wild Boar", rare.substitute, 2, 2, 1, "Gains +1/0 at the end of each round", effect_wild_boar, [])

def effect_starving_heya(step_given, itself):
    n_place_until_5 = 5 - len(itself.Game.dict_players_places[itself.owner]["Friendly Hand"])
    if step_given == step.entrance:
        for n in range(n_place_until_5):
            itself.Game.summon(itself.owner, Hyena(), position=pos.attack)
    check_keywords(step_given, itself)
def Starving_Heya():
    return Player(ID.wildlife, "Starving Heya", rare.star, 6, 2, 2, "Entrance: Summon (5 - the size of your hand) 2;0 Hyenas (ATK)", effect_starving_heya, [])

def effect_hyena(step_given, itself):
    check_keywords(step_given, itself)
def Hyena():
    return Player(ID.wildlife, "Hyena", rare.substitute, 2, 2, 0, "", effect_hyena, [])

def effect_pack_hyena(step_given, itself):
    if step_given == step.entrance:
        n_attackers = len([card for card in itself.Game.dict_players_places[itself.owner]["Friendly Field"] if card.position == pos.attack])
        itself.give_stats(n_attackers, 0)
    check_keywords(step_given, itself)
def Pack_Hyena():
    return Player(ID.wildlife, "Pack Hyena", rare.starter, 4, 3, 3, "Entrance: Gain +1/+0 for each of your attacking players", effect_pack_hyena, [])

def effect_queen_bee(step_given, itself):
    if step_given == step.entrance:
        target_deck = itself.Game.dict_players_places[itself.owner]["Friendly Deck"]
        target_bench = itself.Game.dict_players_places[itself.owner]["Friendly Bench"]
        for i in range(len(target_bench)):
            target_deck.draw()
    check_keywords(step_given, itself)
def Queen_Bee():
    return Player(ID.wildlife, "Queen Bee", rare.starter, 2, 2, 1, "Entrance: Draw a card for each player on your bench", effect_queen_bee, [])

def effect_raging_badger(step_given, itself):
    check_keywords(step_given, itself)
def Raging_Badger():
    return Player(ID.wildlife, "Raging Badger", rare.substitute, 3, 5, 0, "Cannot switch to defense position", effect_raging_badger, [key.stuck_attack])

def effect_angry_rhino(step_given, itself):
    check_keywords(step_given, itself)
def Angry_Rhino():
    return Player(ID.wildlife, "Angry Rhino", rare.substitute, 4, 4, 3, "Last chance, Speed", effect_angry_rhino, [key.last_chance, key.speed])

def fish_out_of_water(step_given, itself):
    check_keywords(step_given, itself)
def Fish_Out_Of_Water():
    return Player(ID.wildlife, "Fish Out Of Water", rare.substitute, 0, 1, 0, "", fish_out_of_water, [])

def effect_quiet_chameleon(step_given, itself):
    check_keywords(step_given, itself)
def Quiet_Chameleon():
    return Player(ID.wildlife, "Quiet Chameleon", rare.substitute, 2, 2, 1, "Cannot be targeted as combat opponent", effect_quiet_chameleon, [key.untargetable_combat])

def effect_locusa_empressa(step_given, itself):
    if step_given == step.injury:
        for n in range(4):
            itself.Game.summon(itself.owner, Locust(), position=pos.attack)
    check_keywords(step_given, itself)
def Locusa_Empressa():
    return Player(ID.wildlife, "Locusa Empressa", rare.star, 4, 3, 3, "Injury: Summon 4 1;0 Locusts (ATK) with Speed", effect_locusa_empressa, [])

def effect_locust(step_given, itself):
    check_keywords(step_given, itself)
def Locust():
    return Player(ID.wildlife, "Locust", rare.substitute, 1, 1, 0, "Speed", effect_locust, [key.speed])

def effect_hound(step_given, itself):
    check_keywords(step_given, itself)
def Hound():
    return Player(ID.wildlife, "Hound", rare.substitute, 1, 1, 0, "Speed", effect_hound, [key.speed])

def effect_hungry_vulture(step_given, itself):
    if step_given == step.injured_friend:
        target_deck = itself.Game.dict_players_places[itself.owner]["Friendly Deck"]
        target_deck.draw()
    check_keywords(step_given, itself)
def Hungry_Vulture():
    return Player(ID.wildlife, "Hungry Vulture", rare.substitute, 3, 1, 2, "When a friendly player is injured, draw a card", effect_hungry_vulture, [])

def effect_proud_lynx(step_given, itself):
    if step_given == step.entrance:
        max_cost_friendly = max([card.cost for card in itself.Game.dict_players_places[itself.owner]["Friendly Field"] if not card == itself], default=0)
        max_cost_opposing = max([card.cost for card in itself.Game.dict_players_places[itself.owner]["Opposing Field"] if not card == itself], default=0)
        if itself.cost > max(max_cost_friendly, max_cost_opposing):
            itself.give_stats(2, 1)
    check_keywords(step_given, itself)
def Proud_Lynx():
    return Player(ID.wildlife, "Proud Lynx", rare.substitute, 3, 2, 2, "Entrance: If it is the most expansive player on the field, gains +2;+1", effect_proud_lynx, [])

def effect_baby_orca(step_given, itself):
    if step_given == step.injury:
        itself.Game.summon(itself.owner, Mother_Orca(), position=pos.attack)
    check_keywords(step_given, itself)
def Baby_Orca():
    return Player(ID.wildlife, "Baby Orca", rare.starter, 4, 2, 2, "Injury: Summon a 4;4 Mother Orca (ATK)", effect_baby_orca, [])

def effect_mother_orca(step_given, itself):
    check_keywords(step_given, itself)
def Mother_Orca():
    return Player(ID.wildlife, "Mother Orca", rare.substitute, 4, 4, 4, "", effect_mother_orca, [])

def effect_necrophagous_swarm(step_given, itself):
    if step_given == step.injured_friend:
        itself.give_stats(1, 1)
    check_keywords(step_given, itself)
def Necrophagous_Swarm():
    return Player(ID.wildlife, "Necrophagous Swarm", rare.star, 3, 1, 1, "When a friendly player is injured, gain +1;+1", effect_necrophagous_swarm, [])

# TACTICS #################################################################################

def effect_howling(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
    for card in target_field:
        card.give_stats(1, 1)
def Howling():
    return Tactic(ID.wildlife, "Howling", rare.substitute, 1, "Give your players +1;+1", effect_howling, [])

def effect_intimidation(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
    if len(target_field) > 0:
        target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Opposing Field"], True, message="Choose the opposing player that gets 0;-3", card=itself)
        target = target_field[target_number]
        target.give_stats(0, -3)
        if target.should_die():
            itself.Game.injure_step([target])
def Intimidation():
    return Tactic(ID.wildlife, "Intimidation", rare.starter, 2, "Last chance, Give 0;-3 to an opposing player", effect_intimidation, [key.last_chance], legal_target=target_in("Opposing Field"))

def effect_fox_brilliance(step_given, itself):
    itself.Game.two_goals[itself.owner] = True
def Fox_Brilliance():
    return Tactic(ID.wildlife, "Fox Brilliance", rare.starter, 3, "When you score this round, score 2 goals", effect_fox_brilliance, [])

def effect_final_charge(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
    for card in target_field:
        card.give_stats(3, 0)
    itself.Game.only_highest_attack = True
    itself.Game.two_goals = {"Player 1": True, "Player 2": True}  # whoever has the highest attack
def Final_Charge():
    return Tactic(ID.wildlife, "Final Charge", rare.star, 7, "Last chance, Give your players +3;0, only the highest attack scores this round, for 2 goals", effect_final_charge, [key.last_chance])

def effect_maternal_scream(step_given, itself):
    target_deck = itself.Game.dict_players_places[itself.owner]["Friendly Deck"]
    n_1_drop = len([card for card in target_deck if (card.cost == 1 and card.type == typecard.player)])
    cards_drawn = []
    while len(cards_drawn) < min(n_1_drop, 2):
        card = target_deck[0]
        if (card.cost == 1 and card.type == typecard.player):
            cards_drawn.append(card)
            target_deck.draw(card_to_draw=card)
        target_deck.shuffle()
def Maternal_Scream():
    return Tactic(ID.wildlife, "Maternal Scream", rare.starter, 2, "Draw 2 1-cost players", effect_maternal_scream, [])

def effect_ambush(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
    to_remove = []
    for card in target_field:
        if (card.position == pos.attack) and not (key.stuck_attack in card.all_keywords()):
            card.change_position(pos.defense)
            if card.should_die():
                to_remove.append(card)
    itself.Game.injure_step(to_remove)
def Ambush():
    return Tactic(ID.wildlife, "Ambush", rare.starter, 3, "Last chance, Change all opposing players to defending position", effect_ambush, [key.last_chance])

def effect_wild_hounds(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
    for n in range(len(target_field)):
        itself.Game.summon(itself.owner, Hound(), position=pos.attack)
def Wild_Hounds():
    return Tactic(ID.wildlife, "Wild Hounds", rare.starter, 2, "Summon a 1;0 Hound (ATK) with Speed for each opposing player", effect_wild_hounds, [])

def effect_jump_attack(step_given, itself):
    friendly_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
    opposing_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
    if len(friendly_field) > 0 and len(opposing_field) > 0:
        own_target_place, own_target_number = itself.Game.ask_for_target(itself.owner, ["Friendly Field"], True, message="First, choose your player that jumps: its ATK is what the opposing player will lose", card=itself)
        own_target = friendly_field[own_target_number]
        position_return = own_target.position
        own_target.change_position(pos.highlighted)
        other_target_place, other_target_number = itself.Game.ask_for_target(itself.owner, ["Opposing Field"], True, message=f"Now choose the opposing player that gets -{own_target.attack};-{own_target.attack} (ATK of {own_target.name})", card=itself)
        other_target = opposing_field[other_target_number]
        own_target.change_position(position_return)
        other_target.give_stats(-own_target.attack, -own_target.attack)
        if other_target.should_die():
            itself.Game.injure_step([other_target])
def Jump_Attack():
    return Tactic(ID.wildlife, "Jump Attack", rare.substitute, 1, "Choose of of your players, with ATK=X, give -X;-X to an opposing player", effect_jump_attack, [], legal_target=target_on_both_fields)

# GEARS ###################################################################################

def Metal_Claw():
    return Gear(ID.wildlife, "Metal Claw", rare.substitute, 2, 2, 0, "Last chance", [key.last_chance])

def Sixth_Sense():
    return Gear(ID.wildlife, "Sixth Sense", rare.substitute, 1, 0, 1, "When you score a goal, draw a card", [key.draw_goal])

dict_wildlife["Cool Ant"] = Cool_Ant
dict_wildlife["Ant"] = Ant
dict_wildlife["Wild Boar"] = Wild_Boar
dict_wildlife["Starving Heya"] = Starving_Heya
dict_wildlife["Hyena"] = Hyena
dict_wildlife["Pack Hyena"] = Pack_Hyena
dict_wildlife["Queen Bee"] = Queen_Bee
dict_wildlife["Raging Badger"] = Raging_Badger
dict_wildlife["Angry Rhino"] = Angry_Rhino
dict_wildlife["Fish Out Of Water"] = Fish_Out_Of_Water
dict_wildlife["Quiet Chameleon"] = Quiet_Chameleon
dict_wildlife["Locusa Empressa"] = Locusa_Empressa
dict_wildlife["Locust"] = Locust
dict_wildlife["Hound"] = Hound
dict_wildlife["Hungry Vulture"] = Hungry_Vulture
dict_wildlife["Proud Lynx"] = Proud_Lynx
dict_wildlife["Baby Orca"] = Baby_Orca
dict_wildlife["Mother Orca"] = Mother_Orca
dict_wildlife["Necrophagous Swarm"] = Necrophagous_Swarm
dict_wildlife["Howling"] = Howling
dict_wildlife["Intimidation"] = Intimidation
dict_wildlife["Fox Brilliance"] = Fox_Brilliance
dict_wildlife["Final Charge"] = Final_Charge
dict_wildlife["Maternal Scream"] = Maternal_Scream
dict_wildlife["Ambush"] = Ambush
dict_wildlife["Wild Hounds"] = Wild_Hounds
dict_wildlife["Jump Attack"] = Jump_Attack
dict_wildlife["Metal Claw"] = Metal_Claw
dict_wildlife["Sixth Sense"] = Sixth_Sense

############################################################################################
# HISTORICAL
############################################################################################

# PLAYERS ##################################################################################

def effect_greedy_pirate(step_given, itself):
    if step_given == step.entrance:
        target_deck = itself.Game.dict_players_places[itself.owner]["Friendly Deck"]
        target_deck.draw()
        target_hand = itself.Game.dict_players_places[itself.owner]["Friendly Hand"]
        target_hand.exile(itself)
    check_keywords(step_given, itself)
def Greedy_Pirate():
    return Player(ID.historical, "Greedy Pirate", rare.substitute, 1, 1, 1, "Entrance: Draw a card, then exile a card", effect_greedy_pirate, [])

def effect_yoga_ninja(step_given, itself):
    if step_given == step.entrance:
        target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
        if any(can_be_moved(card) for card in target_field):
            target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Opposing Field"], True, valid=can_be_moved, message="Choose the opposing player that changes position", card=itself)
            target = target_field[target_number]
            target.change_position(pos.defense if target.position == pos.attack else pos.attack)
            if target.should_die():
                itself.Game.injure_step([target])
    check_keywords(step_given, itself)
def Yoga_Ninja():
    return Player(ID.historical, "Yoga Ninja", rare.substitute, 2, 2, 2, "Entrance: Change an opposing player's position", effect_yoga_ninja, [])

def effect_fancy_merchant(step_given, itself):
    if step_given == step.end_turn:
        if itself.gear != None:
            itself.give_stats(1, 1)
    check_keywords(step_given, itself)
def Fancy_Merchant():
    return Player(ID.historical, "Fancy Merchant", rare.substitute, 2, 2, 2, "At the end of your turn, if it has a gear equipped, gain +1;+1", effect_fancy_merchant, [])

def effect_nepolaon(step_given, itself):
    if step_given == step.entrance and itself.Game.n_cards_played_this_turn > 0:  # a 0;0 Army would just be injured
        itself.Game.summon(itself.owner, Army(itself.Game.n_cards_played_this_turn), position=pos.attack)
    check_keywords(step_given, itself)
def Nepolaon():
    return Player(ID.historical, "Nepolaon", rare.star, 3, 1, 1, "Entrance: Summon an X;X Army (ATK) with X the number of cards you played this turn", effect_nepolaon, [])

def effect_army(step_given, itself):
    check_keywords(step_given, itself)
def Army(X):
    return Player(ID.historical, "Army", rare.substitute, X, X, X, "", effect_army, [])

def effect_lead_general(step_given, itself):
    if step_given == step.entrance:
        for n in range(itself.Game.n_cards_played_this_turn):
            itself.Game.summon(itself.owner, Musketeer(), position=pos.attack)
    check_keywords(step_given, itself)
def Lead_General():
    return Player(ID.historical, "Lead General", rare.starter, 2, 1, 0, "Entrance: Summon a Musketeer for each card you played this turn", effect_lead_general, [])

def effect_musketeer(step_given, itself):
    check_keywords(step_given, itself)
def Musketeer():
    return Player(ID.historical, "Musketeer", rare.substitute, 1, 1, 0, "", effect_musketeer, [])

def effect_zealous_monk(step_given, itself):
    if step_given == step.injury:
        target_deck = itself.Game.dict_players_places[itself.owner]["Friendly Deck"]
        target_deck.draw()
    check_keywords(step_given, itself)
def Zealous_Monk():
    return Player(ID.historical, "Zealous Monk", rare.substitute, 2, 1, 2, "Injury: Draw a card", effect_zealous_monk, [])

def effect_philosopher(step_given, itself):
    if step_given == step.tactic_played:
        target_deck = itself.Game.dict_players_places[itself.owner]["Friendly Deck"]
        target_deck.draw()
    check_keywords(step_given, itself)
def Philosopher():
    return Player(ID.historical, "Philosopher", rare.substitute, 4, 3, 3, "When you play a tactic from hand, draw a card", effect_philosopher, [])

def effect_old_archer(step_given, itself):
    check_keywords(step_given, itself)
def Old_Archer():
    return Player(ID.historical, "Old Archer", rare.substitute, 1, 1, 0, "Distance", effect_old_archer, [key.distance])

def effect_stinking_neanderthal(step_given, itself):
    if step_given == step.entrance:
        target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
        target_bench = itself.Game.dict_players_places[itself.owner]["Opposing Bench"]
        if len(target_field) > 0:
            target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Opposing Field"], True, message="Choose the opposing player to send to the bench", card=itself)
            target = target_field[target_number]
            target.move_to(target_bench)
    check_keywords(step_given, itself)
def Stinking_Neanderthal():
    return Player(ID.historical, "Stinking Neanderthal", rare.substitute, 1, 0, 1, "Entrance: Send an opposing player to the bench", effect_stinking_neanderthal, [])

def effect_fire_juggler(step_given, itself):
    if step_given == step.draw:
        target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
        if len(target_field) > 0:
            n_target = random.randint(0, len(target_field) - 1)
            target = target_field[n_target]
            if target.attack > 0 and target.defense > 0:
                if random.randint(0, 1) == 0:
                    target.give_stats(-1, 0)
                else:
                    target.give_stats(0, -1)
            elif target.attack > 0:
                target.give_stats(-1, 0)
            elif target.defense > 0:
                target.give_stats(0, -1)
            if target.should_die():
                itself.Game.injure_step([target])
    check_keywords(step_given, itself)
def Fire_Juggler():
    return Player(ID.historical, "Fire Juggler", rare.starter, 2, 1, 2, "When you draw a card, give -1;0 or 0;-1 randomly to a random opposing player", effect_fire_juggler, [])

def effect_snake(step_given, itself):
    check_keywords(step_given, itself)
def Snake():
    return Player(ID.historical, "Snake", rare.substitute, 1, 1, 1, "", effect_snake, [])

def effect_last_emperor(step_given, itself):
    if step_given == step.entrance:
        self_score = itself.Game.score[itself.owner]
        other_player = "Player 1" if itself.owner == "Player 2" else "Player 2"
        other_score = itself.Game.score[other_player]
        if self_score < other_score:
            target_deck = itself.Game.dict_players_places[itself.owner]["Friendly Deck"]
            target_deck.draw()
            target_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
            for card in target_field:
                card.wake_up()
            itself.Game.send(itself.Game.active_player, {"action": "activate_all"})
            itself.Game.thinking[itself.owner][0] = itself.Game.round + itself.Game.bonus_thinking[itself.owner]
            itself.Game.thinking[itself.owner][1] = itself.Game.round + itself.Game.bonus_thinking[itself.owner]
            itself.Game.send_thinking(itself.owner)
    check_keywords(step_given, itself)
def Last_Emperor():
    return Player(ID.historical, "Last Emperor", rare.star, 10, 5, 5, "Entrance: If you are losing, start a new turn", effect_last_emperor, [])

def effect_boarding_corsair(step_given, itself):
    if step_given == step.end_round:
        itself.Game.injure_step([itself])
    check_keywords(step_given, itself)
def Boarding_Corsair():
    return Player(ID.historical, "Boarding Corsair", rare.substitute, 1, 2, 1, "Speed, Flying, Destroy Boarding Corsair at the end of this round", effect_boarding_corsair, [key.speed, key.flying])            
           
# TACTICS #################################################################################

def effect_bad_reveal(step_given, itself):
    to_remove = []
    for field in [itself.Game.dict_players_places[itself.owner]["Opposing Field"], itself.Game.dict_players_places[itself.owner]["Friendly Field"]]:
        for card in field:
            if ((card.position == pos.attack) and (not (key.stuck_attack in card.all_keywords())) and card.attack > card.defense):
                card.change_position(pos.defense)
            if ((card.position == pos.defense) and (not (key.stuck_defense in card.all_keywords())) and card.defense > card.attack):
                card.change_position(pos.attack)
            if card.should_die():
                to_remove.append(card)
    itself.Game.injure_step(to_remove)
def Bad_Reveal():
    return Tactic(ID.historical, "Bad Reveal", rare.starter, 3, "Change all players to their worst position (no change if ATK = DEF)", effect_bad_reveal, [])

def effect_hidden_treasure(step_given, itself):
    target_deck = itself.Game.dict_players_places[itself.owner]["Friendly Deck"]
    target_deck.draw()
    target_deck.draw()
def Hidden_Treasure():
    return Tactic(ID.historical, "Hidden Treasure", rare.substitute, 3, "Last chance, Draw 2 cards", effect_hidden_treasure, [key.last_chance])

def effect_escape_smoke(step_given, itself):
    friendly_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
    opposing_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
    if len(friendly_field) > 0:
        staying = friendly_field[random.randint(0, len(friendly_field) - 1)]
        for card in list(friendly_field):  # a copy, since cards leave the field during the loop
            if card != staying:
                card.move_to(itself.Game.dict_players_places[itself.owner]["Friendly Bench"])
    if len(opposing_field) > 0:
        staying = opposing_field[random.randint(0, len(opposing_field) - 1)]
        for card in list(opposing_field):
            if card != staying:
                card.move_to(itself.Game.dict_players_places[itself.owner]["Opposing Bench"])
def Escape_Smoke():
    return Tactic(ID.historical, "Escape Smoke", rare.star, 3, "Last chance, Move all players to the bench except one for each team (randomly)", effect_escape_smoke, [key.last_chance])

def effect_leech_treatment(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
    target_deck = itself.Game.dict_players_places[itself.owner]["Friendly Deck"]
    if any(has_defense(card) for card in target_field):
        target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Friendly Field"], True, valid=has_defense, message="Choose your player that gets 0;-1 (you then draw a card)", card=itself)
        target = target_field[target_number]
        target.give_stats(0, -1)
        if target.should_die():
            itself.Game.injure_step([target])
        target_deck.draw()
def Leech_Treatment():
    return Tactic(ID.historical, "Leech Treatment", rare.substitute, 0, "Give 0;-1 to a friendly player (with DEF > 0), then draw a card", effect_leech_treatment, [], legal_target=target_in("Friendly Field", legal=has_defense))

def effect_backstabbing(step_given, itself):
    friendly_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
    opposing_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
    if (len(friendly_field) + len(opposing_field)) > 0:
        target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Friendly Field", "Opposing Field"], True, message="Choose the player, from either team, whose position stat loses as much as its other stat", card=itself)
        target = itself.Game.dict_players_places[itself.owner][target_place][target_number]
        if target.position == pos.attack:
            target.give_stats(-target.defense, 0)
        elif target.position == pos.defense:
            target.give_stats(0, -target.attack)
        if target.should_die():
            itself.Game.injure_step([target])
def Backstabbing():
    return Tactic(ID.historical, "Backstabbing", rare.starter, 2, "Last chance, Inflict damage to the position stat of a player equal to its other stat", effect_backstabbing, [key.last_chance], legal_target=target_in("Friendly Field", "Opposing Field"))

def effect_stance_change(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
    if any(can_be_moved(card) for card in target_field):
        target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Friendly Field"], True, valid=can_be_moved, message="Choose your player that changes position", card=itself)
        target = target_field[target_number]
        target.change_position(pos.defense if target.position == pos.attack else pos.attack)
        if target.should_die():
            itself.Game.injure_step([target])
def Stance_Change():
    return Tactic(ID.historical, "Stance Change", rare.starter, 1, "Last chance, Change a friendly player's position", effect_stance_change, [key.last_chance], legal_target=target_in("Friendly Field", legal=can_be_moved))

def effect_shadowy_steps(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
    target_hand = itself.Game.dict_players_places[itself.owner]["Friendly Hand"]
    target_exile = itself.Game.dict_players_places[itself.owner]["Friendly Exile"]
    if len(target_field) > 0:
        target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Friendly Field"], True, message="Choose your player that returns to your hand, costing 1 less", card=itself)
        target = target_field[target_number]
        target.remove_gear()
        target.keywords = target.init_keywords
        target.reset()
        target.change_cost(target.cost - 1)
        if len(target_hand) < 7:
            target.move_to(target_hand)
        else:
            target.move_to(target_exile)
            for card in target_field:
                card.effect(step.exile, card)
def Shadowy_Steps():
    return Tactic(ID.historical, "Shadowy Steps", rare.starter, 0, "Choose a friendly player to send it to your hand, reduce its cost by 1", effect_shadowy_steps, [], legal_target=target_in("Friendly Field"))

def effect_specialization(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
    for card in target_field:
        if card.position == pos.attack:
            card.give_stats(+card.defense, -card.defense)
        elif card.position == pos.defense:
            card.give_stats(-card.attack, +card.attack)
def Specialization():
    return Tactic(ID.historical, "Specialization", rare.starter, 2, "Last chance, Transfer the other stat of all your players to their position stat", effect_specialization, [key.last_chance])
        
# GEARS ###################################################################################

def Old_Compass():
    return Gear(ID.historical, "Old Compass", rare.starter, 2, 0, 1, "Draw a card at the end of your turn", [key.draw_end_turn])

def Farmer_Rake():
    return Gear(ID.historical, "Farmer Rake", rare.substitute, 4, 2, 2, "Draw a card each time this player has its stats reduced", [key.draw_stat_reduced])

def Pharaoh_Sceptre():
    return Gear(ID.historical, "Pharaoh Sceptre", rare.star, 6, 3, 3, "At the end of your turn, draw a card, summon a 1;1 Snake (ATK), deal -1;-1 to a random opposing player, give +1;+1 to a random friendly player", [key.summon_snake, key.draw_end_turn, key.give_m1_m1, key.give_p1_p1])

def Wooden_Bow():
    return Gear(ID.historical, "Wooden Bow", rare.substitute, 2, 2, 0, "Distance", [key.distance])

dict_historical["Greedy Pirate"] = Greedy_Pirate
dict_historical["Yoga Ninja"] = Yoga_Ninja
dict_historical["Fancy Merchant"] = Fancy_Merchant
dict_historical["Nepolaon"] = Nepolaon
dict_historical["Lead General"] = Lead_General
dict_historical["Musketeer"] = Musketeer
dict_historical["Zealous Monk"] = Zealous_Monk
dict_historical["Philosopher"] = Philosopher
dict_historical["Old Archer"] = Old_Archer
dict_historical["Stinking Neanderthal"] = Stinking_Neanderthal
dict_historical["Fire Juggler"] = Fire_Juggler
dict_historical["Snake"] = Snake
dict_historical["Last Emperor"] = Last_Emperor
dict_historical["Boarding Corsair"] = Boarding_Corsair
dict_historical["Bad Reveal"] = Bad_Reveal
dict_historical["Hidden Treasure"] = Hidden_Treasure
dict_historical["Escape Smoke"] = Escape_Smoke
dict_historical["Leech Treatment"] = Leech_Treatment
dict_historical["Backstabbing"] = Backstabbing
dict_historical["Stance Change"] = Stance_Change
dict_historical["Shadowy Steps"] = Shadowy_Steps
dict_historical["Specialization"] = Specialization
dict_historical["Old Compass"] = Old_Compass
dict_historical["Farmer Rake"] = Farmer_Rake
dict_historical["Pharaoh Sceptre"] = Pharaoh_Sceptre
dict_historical["Wooden Bow"] = Wooden_Bow

############################################################################################
# FANTASY
############################################################################################

# PLAYERS ##################################################################################

def effect_elise_ice_princess(step_given, itself):
    if step_given == step.end_turn:
        thinking = itself.Game.thinking[itself.owner][0]
        if thinking > 0:
            itself.Game.thinking[itself.owner][0] = 0
            itself.Game.send_thinking(itself.owner)
            itself.Game.summon(itself.owner, Iceman(thinking), position=pos.attack)
    check_keywords(step_given, itself)
def Elise_Ice_Princess():
    return Player(ID.fantasy, "Elise, Ice Princess", rare.star, 1, 1, 1, "At the end of your turn, set your leftover thinking from X to 0, and summon an X;X Iceman (ATK)", effect_elise_ice_princess, [])

def effect_iceman(step_given, itself):
    check_keywords(step_given, itself)
def Iceman(X):
    return Player(ID.fantasy, "Iceman", rare.substitute, X, X, X, "", effect_iceman, [])

def effect_bothered_ogre(step_given, itself):
    if step_given == step.end_round:
        itself.give_stats(-1, -1)
        if itself.should_die():
            itself.Game.injure_step([itself])
    check_keywords(step_given, itself)
def Bothered_Ogre():
    return Player(ID.fantasy, "Bothered Ogre", rare.substitute, 1, 2, 3, "Gains -1;-1 at the end of each round", effect_bothered_ogre, [])

def effect_wizard_apprentice(step_given, itself):
    if step_given == step.start_turn:
        thinking = itself.Game.thinking[itself.owner][0]
        itself.Game.thinking[itself.owner][0] = thinking + 1
        itself.Game.send_thinking(itself.owner)
    check_keywords(step_given, itself)
def Wizard_Apprentice():
    return Player(ID.fantasy, "Wizard Apprentice", rare.substitute, 2, 1, 2, "Gain 1 thinking at the start of your turn", effect_wizard_apprentice, [])

def effect_sleeping_dragon(step_given, itself):
    check_keywords(step_given, itself)
def Sleeping_Dragon():
    return Player(ID.fantasy, "Sleeping Dragon", rare.substitute, 5, 0, 7, "Can only be in defense position", effect_sleeping_dragon, [key.stuck_defense])

def effect_dwarf_prince(step_given, itself):
    if step_given == step.injury:
        itself.Game.score_goal(itself.owner)
    check_keywords(step_given, itself)
def Dwarf_Prince():
    return Player(ID.fantasy, "Dwarf Prince", rare.starter, 7, 5, 6, "Injury: Score 1 goal", effect_dwarf_prince, [])

def effect_reflection(step_given, itself):
    check_keywords(step_given, itself)
def Reflection(X):
    return Player(ID.fantasy, "Reflection", rare.substitute, X, 1, X, "", effect_reflection, [])

def effect_scared_fairy(step_given, itself):
    if step_given == step.entrance:
        target_deck = itself.Game.dict_players_places[itself.owner]["Friendly Deck"]
        n_5_def = len([card for card in target_deck if (card.type == typecard.player and card.defense >= 5)])
        cards_drawn = []
        while len(cards_drawn) < min(n_5_def, 1):
            card = target_deck[0]
            if (card.type == typecard.player and card.defense >=5):
                cards_drawn.append(card)
                target_deck.draw(card_to_draw=card)
            target_deck.shuffle()
    check_keywords(step_given, itself)
def Scared_Fairy():
    return Player(ID.fantasy, "Scared Fairy", rare.substitute, 4, 3, 3, "Entrance: Draw a player with DEF 5 or more", effect_scared_fairy, [])

def effect_elf_archer(step_given, itself):
    if step_given == step.attacked:
        if itself.position == pos.defense:
            itself.change_position(pos.attack)
            if itself.should_die():
                itself.Game.injure_step([itself])
    check_keywords(step_given, itself)
def Elf_Archer():
    return Player(ID.fantasy, "Elf Archer", rare.substitute, 3, 1, 4, "Distance, Can attack in defending position (with its DEF) and then switches to attack position", effect_elf_archer, [key.distance, key.defender_attack])

def effect_morphing_chimera(step_given, itself):
    if step_given == step.entrance:
        thinking = itself.Game.thinking[itself.owner][0]
        itself.Game.thinking[itself.owner][0] = 0
        itself.Game.send_thinking(itself.owner)
        itself.give_stats(-itself.attack + thinking, -itself.defense + thinking)
        if itself.should_die():
            itself.Game.injure_step([itself])
    check_keywords(step_given, itself)
def Morphing_Chimera():
    return Player(ID.fantasy, "Morphing Chimera", rare.substitute, 1, 1, 1, "Entrance: Sets your thinking from X to 0 and sets this player's stats to X;X", effect_morphing_chimera, [])

def effect_tiny_woodcarver(step_given, itself):
    if step_given == step.gear_played:
        itself.Game.summon(itself.owner, Wooden_Chest(), position=pos.defense)
    check_keywords(step_given, itself)
def Tiny_Woodcarver():
    return Player(ID.fantasy, "Tiny Woodcarver", rare.substitute, 2, 2, 1, "When you play a gear, summon a 0;1 Wooden Chest (DEF) that draws when injured", effect_tiny_woodcarver, [])

def effect_wooden_chest(step_given, itself):
    if step_given == step.injury:
        target_deck = itself.Game.dict_players_places[itself.owner]["Friendly Deck"]
        target_deck.draw()
    check_keywords(step_given, itself)
def Wooden_Chest():
    return Player(ID.fantasy, "Wooden Chest", rare.substitute, 1, 0, 1, "Injury: Draw a card", effect_wooden_chest, [])

def effect_ancient_professor(step_given, itself):
    if step_given == step.entrance:
        itself.Game.thinking[itself.owner][0] = itself.Game.round
        itself.Game.send_thinking(itself.owner)
    check_keywords(step_given, itself)
def Ancient_Professor():
    return Player(ID.fantasy, "Ancient Professor", rare.starter, 8, 4, 5, "Entrance: Sets your thinking to the turn number", effect_ancient_professor, [])

def effect_toy_creator(step_given, itself):
    check_keywords(step_given, itself)
def Toy_Creator():
    return Player(ID.fantasy, "Toy Creator", rare.starter, 4, 3, 2, "Your gears cost one less", effect_toy_creator, [key.reduce_gear_cost])

def effect_solitary_hero(step_given, itself):
    if step_given == step.entrance:
        target_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
        if len(target_field) == 1:
            itself.give_stats(1, 1)
    check_keywords(step_given, itself)
def Solitary_Hero():
    return Player(ID.fantasy, "Solitary Hero", rare.substitute, 1, 0, 1, "Entrance: Gains +1;+1 if it is the only player on your field", effect_solitary_hero, [])

def effect_goblin(step_given, itself):
    check_keywords(step_given, itself)
def Goblin():
    return Player(ID.fantasy, "Goblin", rare.substitute, 2, 1, 2, "", effect_goblin, [])

def effect_arwen_queen_of_love(step_given, itself):
    if step_given == step.entrance:
        itself.Game.bonus_thinking["Player 1"] += 3
        itself.Game.bonus_thinking["Player 2"] += 3
    check_keywords(step_given, itself)
def Arwen_Queen_of_Love():
    return Player(ID.fantasy, "Arwen, Queen of Love", rare.star, 6, 2, 5, "Entrance: Both players gain 3 thinking for the rest of the game (starting next turn)", effect_arwen_queen_of_love, [])

def effect_guarded_princess(step_given, itself):
    if step_given == step.entrance:
        itself.Game.summon(itself.owner, Huge_Knight(), position=pos.defense)
    check_keywords(step_given, itself)
def Guarded_Princess():
    return Player(ID.fantasy, "Guarded Princess", rare.substitute, 5, 1, 0, "Entrance: Summon a 5;5 Huge Knight (DEF)", effect_guarded_princess, [])

def effect_huge_knight(step_given, itself):
    check_keywords(step_given, itself)
def Huge_Knight():
    return Player(ID.fantasy, "Huge Knight", rare.substitute, 5, 5, 5, "", effect_huge_knight, [])

# TACTICS #################################################################################

def effect_magic_brew(step_given, itself):
    itself.Game.bonus_thinking[itself.owner] += 1
def Magic_Brew():
    return Tactic(ID.fantasy, "Magic Brew", rare.starter, 2, "Gain 1 thinking for the rest of the game (starting next turn)", effect_magic_brew, [])

def effect_motivation_spell(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
    for card in target_field:
        card.keywords.append(key.defender_attack)
def Motivation_Spell():
    return Tactic(ID.fantasy, "Motivation Spell", rare.starter, 1, "Your players can attack in defense position (with their DEF)", effect_motivation_spell, [])

def effect_magic_mirror(step_given, itself):
    opposing_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
    for card in opposing_field:
        itself.Game.summon(itself.owner, Reflection(card.get_position_stat()), position=pos.defense)
def Magic_Mirror():
    return Tactic(ID.fantasy, "Magic Mirror", rare.star, 6, "Summon a 1;X Reflection (DEF) for each opposing player, with X their position stat", effect_magic_mirror, [])

def effect_mystical_dance(step_given, itself):
        itself.Game.thinking[itself.owner][0] += 3
        itself.Game.send_thinking(itself.owner)
def Mystical_Dance():
    return Tactic(ID.fantasy, "Mystical Dance", rare.substitute, 2, "Gain 3 thinking this turn", effect_mystical_dance, [])

def effect_witch_glare(step_given, itself):
    to_remove = []
    for card in itself.Game.dict_players_places[itself.owner]["Friendly Field"]:
        if (card.position == pos.attack) and (not (key.stuck_attack in card.all_keywords())):
            card.change_position(pos.defense)
        if card.should_die():
            to_remove.append(card)
    for card in itself.Game.dict_players_places[itself.owner]["Opposing Field"]:
        if (card.position == pos.attack) and (not (key.stuck_attack in card.all_keywords())):
            card.change_position(pos.defense)
        if card.should_die():
            to_remove.append(card)
    itself.Game.injure_step(to_remove)
def Witch_Glare():
    return Tactic(ID.fantasy, "Witch Glare", rare.starter, 4, "Last chance, Change all players to defense position", effect_witch_glare, [key.last_chance])

def effect_aura_projection(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
    other_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
    if len(target_field) > 0:
        target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Friendly Field"], True, message="Choose your player that gets -1;-1, then all opposing players lose its position stat", card=itself)
        target = target_field[target_number]
        target.give_stats(-1, -1)
        damage = target.get_position_stat()
        if target.should_die():
            itself.Game.injure_step([target])
        else:
            to_remove = []
            for card in other_field:
                card.give_stats(-damage, -damage)
                if card.should_die():
                    to_remove.append(card)
            itself.Game.injure_step(to_remove)
def Aura_Projection():
    return Tactic(ID.fantasy, "Aura Projection", rare.starter, 3, "Give -1;-1 to a friendly player, then give -X;-X to all opposing players, with X your selected player's position stat", effect_aura_projection, [], legal_target=target_in("Friendly Field"))

def effect_goblin_swarm(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
    for card in target_field:
        card.keywords.append(key.summon_goblin)
def Goblin_Swarm():
    return Tactic(ID.fantasy, "Goblin Swarm", rare.substitute, 3, "Give your player: Injury: summon a 1;2 Goblin (DEF)", effect_goblin_swarm, [])

# GEARS ###################################################################################

def Lucky_Charm():
    return Gear(ID.fantasy, "Lucky Charm", rare.substitute, 1, 0, 1, "After you are attacked, gain 0;+1", [key.gain_0_p1_when_defends])

def Strange_Stone():
    return Gear(ID.fantasy, "Strange Stone", rare.starter, 2, 1, 1, "When your position stat reaches 0, give your other stat to all friendly players", [key.give_stat_when_injured])

def Heart_of_the_Land():
    return Gear(ID.fantasy, "Heart of the Land", rare.star, 3, 1, 1, "At the end of your turn, set your attack and defense to the highest on the field", [key.set_max_stats])

dict_fantasy["Elise, Ice Princess"] = Elise_Ice_Princess
dict_fantasy["Bothered Ogre"] = Bothered_Ogre
dict_fantasy["Wizard Apprentice"] = Wizard_Apprentice
dict_fantasy["Sleeping Dragon"] = Sleeping_Dragon
dict_fantasy["Dwarf Prince"] = Dwarf_Prince
dict_fantasy["Scared Fairy"] = Scared_Fairy
dict_fantasy["Elf Archer"] = Elf_Archer
dict_fantasy["Morphing Chimera"] = Morphing_Chimera
dict_fantasy["Tiny Woodcarver"] = Tiny_Woodcarver
dict_fantasy["Wooden Chest"] = Wooden_Chest
dict_fantasy["Ancient Professor"] = Ancient_Professor
dict_fantasy["Toy Creator"] = Toy_Creator
dict_fantasy["Solitary Hero"] = Solitary_Hero
dict_fantasy["Goblin"] = Goblin
dict_fantasy["Arwen, Queen of Love"] = Arwen_Queen_of_Love
dict_fantasy["Guarded Princess"] = Guarded_Princess
dict_fantasy["Huge Knight"] = Huge_Knight
dict_fantasy["Magic Brew"] = Magic_Brew
dict_fantasy["Motivation Spell"] = Motivation_Spell
dict_fantasy["Magic Mirror"] = Magic_Mirror
dict_fantasy["Mystical Dance"] = Mystical_Dance
dict_fantasy["Witch Glare"] = Witch_Glare
dict_fantasy["Aura Projection"] = Aura_Projection
dict_fantasy["Goblin Swarm"] = Goblin_Swarm
dict_fantasy["Lucky Charm"] = Lucky_Charm
dict_fantasy["Strange Stone"] = Strange_Stone
dict_fantasy["Heart of the Land"] = Heart_of_the_Land

############################################################################################
# FUTURISTIC
############################################################################################

# PLAYERS ##################################################################################

def effect_shrinker(step_given, itself):
    if step_given == step.entrance:
        target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
        if len(target_field) > 0:
            target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Opposing Field"], True, message="Choose the opposing player that gets -1;0", card=itself)
            target = target_field[target_number]
            target.give_stats(-1, 0)
            if target.should_die():
                itself.Game.injure_step([target])
    check_keywords(step_given, itself)
def Shrinker():
    return Player(ID.futuristic, "Shrinker", rare.substitute, 1, 0, 1, "Entrance: Give -1;0 to an opposing player", effect_shrinker, [])

def effect_acid_blob(step_given, itself):
    if step_given == step.injury:
        target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
        if len(target_field) > 0:
            itself.Game.injure_step([target_field[random.randint(0, len(target_field) - 1)]])
    check_keywords(step_given, itself)
def Acid_Blob():
    return Player(ID.futuristic, "Acid Blob", rare.substitute, 3, 1, 2, "Injury: Injure a random opposing player", effect_acid_blob, [])

def effect_friendly_robot(step_given, itself):
    if step_given == step.entrance:
        for n in range(2):
            itself.Game.summon(itself.owner, Robot(), position=pos.defense)
    check_keywords(step_given, itself)
def Friendly_Robot():
    return Player(ID.futuristic, "Friendly Robot", rare.substitute, 2, 0, 1, "Entrance: Summon two 0;1 Robot (DEF)", effect_friendly_robot, [])

def effect_robot(step_given, itself):
    check_keywords(step_given, itself)
def Robot():
    return Player(ID.futuristic, "Robot", rare.substitute, 1, 0, 1, "", effect_robot, [])

def effect_giant_metal_robot(step_given, itself):
    check_keywords(step_given, itself)
def Giant_Metal_Robot():
    return Player(ID.futuristic, "Giant Metal Robot", rare.star, 7, 4, 7, "The opposing team cannot score goals", effect_giant_metal_robot, [key.no_opposing_goals])

def effect_sentient_barrier(step_given, itself):
    check_keywords(step_given, itself)
def Sentient_Barrier():
    return Player(ID.futuristic, "Sentient Barrier", rare.starter, 5, 2, 5, "Players can't leave the bench", effect_sentient_barrier, [key.no_leaving_bench])

def effect_king_blobst_III(step_given, itself):
    if step_given == step.injury:
        for n in range(3):
            itself.Game.summon(itself.owner, Acid_Blob(), position=pos.defense)
    check_keywords(step_given, itself)
def King_Blobst_III():
    return Player(ID.futuristic, "King Blobst III", rare.star, 6, 3, 3, "Injury: Summon three Acid Blobs (DEF)", effect_king_blobst_III, [])        

def effect_napping_martian(step_given, itself):
    if step_given == step.entrance:
        target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
        target_hand = itself.Game.dict_players_places[itself.owner]["Opposing Hand"]
        target_exiled = itself.Game.dict_players_places[itself.owner]["Opposing Exile"]
        if any(costs_2_or_less(card) for card in target_field):
            target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Opposing Field"], True, valid=costs_2_or_less, message="Choose the opposing player, costing 2 or less, that returns to its hand", card=itself)
            target = target_field[target_number]
            target.remove_gear()
            target.keywords = target.init_keywords
            target.reset()
            if len(target_hand) < 7:
                target.move_to(target_hand)
            else:
                target.move_to(target_exiled)
                for card in target_field:
                    card.effect(step.exile, card)
    check_keywords(step_given, itself)
def Napping_Martian():
    return Player(ID.futuristic, "Napping Martian", rare.substitute, 2, 1, 2, "Entrance: Send an opposing player costing 2 or less to its hand", effect_napping_martian, [])

def effect_alien(step_given, itself):
    check_keywords(step_given, itself)
def Alien():
    return Player(ID.futuristic, "Alien", rare.substitute, 1, 1, 1, "", effect_alien, [])

def effect_supercomputer(step_given, itself):
    if step_given == step.entrance:
        target_deck = itself.Game.dict_players_places[itself.owner]["Friendly Deck"]
        n_tactic = len([card for card in target_deck if (card.type == typecard.tactic)])
        cards_drawn = []
        while len(cards_drawn) < min(n_tactic, 2):
            card = target_deck[0]
            if (card.type == typecard.tactic):
                cards_drawn.append(card)
                target_deck.draw(card_to_draw=card)
            target_deck.shuffle()
    check_keywords(step_given, itself)
def Supercomputer():
    return Player(ID.futuristic, "Supercomputer", rare.substitute, 4, 2, 2, "Entrance: Draw 2 tactics", effect_supercomputer, [])

def effect_general_bzorg(step_given, itself):
    if step_given == step.entrance:
        target_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
        for card in target_field:
            if not card.name == "General Bzorg":
                card.effect(step.entrance, card)
    check_keywords(step_given, itself)
def General_Bzorg():
    return Player(ID.futuristic, "General Bzorg", rare.star, 5, 4, 4, "Entrance: Activate the Entrance effect of all friendly players (except General Bzorgs)", effect_general_bzorg, [])

def effect_small_vacuum(step_given, itself):
    if step_given == step.entrance:
        target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
        if any(costs_2_or_less(card) for card in target_field):
            target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Opposing Field"], True, valid=costs_2_or_less, message=f"Choose the opposing player, costing 2 or less, whose stats go to {itself.name}", card=itself)
            target = target_field[target_number]
            itself.give_stats(target.attack, target.defense)
            target.give_stats(-target.attack, -target.defense)
            if target.should_die():
                itself.Game.injure_step([target])
    check_keywords(step_given, itself)
def Small_Vacuum():
    return Player(ID.futuristic, "Small Vacuum", rare.substitute, 4, 1, 1, "Entrance: Steal the stats of an opposing player costing 2 or less", effect_small_vacuum, [])

def sentient_bomb(step_given, itself):
    if step_given == step.injury:
        itself.Game.injure_step(itself.Game.dict_players_places[itself.owner]["Opposing Field"])
    check_keywords(step_given, itself)
def Sentient_Bomb():
    return Player(ID.futuristic, "Sentient Bomb", rare.starter, 4, 0, 1, "Injury: Injure all opposing players", sentient_bomb, [])

# TACTICS #################################################################################

def effect_nuclear_bomb(step_given, itself):
    itself.Game.injure_step(itself.Game.dict_players_places[itself.owner]["Opposing Field"])
    itself.Game.injure_step(itself.Game.dict_players_places[itself.owner]["Friendly Field"])
def Nuclear_Bomb():
    return Tactic(ID.futuristic, "Nuclear Bomb", rare.starter, 6, "Injure all players", effect_nuclear_bomb, [])

def effect_time_rewind(step_given, itself):
    places = itself.Game.dict_players_places[itself.owner]
    for side in ("Friendly", "Opposing"):
        hand = places[f"{side} Hand"]
        for card in list(places[f"{side} Field"]):
            card.remove_gear(change_stats=False)  # reset() puts the stats back
            card.keywords = card.init_keywords
            card.reset()
            card.move_to(hand if len(hand) < 7 else places[f"{side} Exile"])
def Time_Rewind():
    return Tactic(ID.futuristic, "Time Rewind", rare.star, 5, "Send all players back to their owner's hand", effect_time_rewind, [], legal_target=target_in("Friendly Field", "Opposing Field"))

def effect_reprogram(step_given, itself):
    self_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
    other_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
    if (len(self_field) + len(other_field)) > 0:
        target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Friendly Field", "Opposing Field"], True, message="Choose the player, from either team, whose ATK and DEF are exchanged", card=itself)
        target = itself.Game.dict_players_places[itself.owner][target_place][target_number]
        target.give_stats(-target.attack + target.defense, -target.defense + target.attack)
        if target.should_die():
            itself.Game.injure_step([target])
def Reprogram():
    return Tactic(ID.futuristic, "Reprogram", rare.substitute, 1, "Last chance, Exchange a player's ATK and DEF", effect_reprogram, [key.last_chance], legal_target=target_in("Friendly Field", "Opposing Field"))

def effect_mini_disintegration(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
    target_exiled = itself.Game.dict_players_places[itself.owner]["Opposing Exile"]
    if any(wears_gear(card) for card in target_field):
        target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Opposing Field"], True, valid=wears_gear, message="Choose the opposing player whose gear is exiled", card=itself)
        target = target_field[target_number]
        gear = target.gear
        target.remove_gear()
        gear.move_to(target_exiled)
        if target.should_die():
            itself.Game.injure_step([target])
        for card in target_field:
            card.effect(step.exile, card)
def Mini_Disintegration():
    return Tactic(ID.futuristic, "Mini Disintegration", rare.starter, 2, "Exile an opposing player's gear", effect_mini_disintegration, [], legal_target=target_in("Opposing Field", legal=wears_gear))

def effect_electrotrap(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
    if any(is_attacking(card) for card in target_field):
        target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Opposing Field"], True, valid=is_attacking, message="Choose the attacking opposing player to injure", card=itself)
        itself.Game.injure_step([target_field[target_number]])
def Electrotrap():
    return Tactic(ID.futuristic, "Electrotrap", rare.substitute, 3, "Injure an opposing player in attack position", effect_electrotrap, [], legal_target=target_in("Opposing Field", legal=is_attacking))

def effect_laser_beam(step_given, itself):
    self_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
    other_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
    if (len(self_field) + len(other_field)) > 0:
        target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Friendly Field", "Opposing Field"], True, message="Choose the player, from either team, that gets -3;-3", card=itself)
        target = itself.Game.dict_players_places[itself.owner][target_place][target_number]
        target.give_stats(-3, -3)
        if target.should_die():
            itself.Game.injure_step([target])
def Laser_Beam():
    return Tactic(ID.futuristic, "Laser Beam", rare.substitute, 2, "Give -3;-3 to a player", effect_laser_beam, [], legal_target=target_in("Friendly Field", "Opposing Field"))

def effect_lightning_barrage(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
    to_remove = []
    for card in target_field:
        card.give_stats(-2, -2)
        if card.should_die():
            to_remove.append(card)
    itself.Game.injure_step(to_remove)
def Lightning_Barrage():
    return Tactic(ID.futuristic, "Lightning Barrage", rare.starter, 4, "Give -2;-2 to all opposing players", effect_lightning_barrage, [])

def effect_bzzzt(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
    if len(target_field) > 0:
        target = target_field[random.randint(0, len(target_field) - 1)]
        target.give_stats(-1, -1)
        if target.should_die():
            itself.Game.injure_step([target])
def Bzzzt():
    return Tactic(ID.futuristic, "Bzzzt", rare.substitute, 0, "Last chance, Give -1;-1 to a random opposing player", effect_bzzzt, [key.last_chance])

def effect_alien_abduction(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
    target_hand = itself.Game.dict_players_places[itself.owner]["Opposing Hand"]
    target_exiled = itself.Game.dict_players_places[itself.owner]["Opposing Exile"]
    if len(target_field) > 0:
        target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Opposing Field"], True, message="Choose the opposing player that returns to its hand", card=itself)
        target = target_field[target_number]
        target.remove_gear()
        target.keywords = target.init_keywords
        target.reset()
        if len(target_hand) < 7:
            target.move_to(target_hand)
        else:
            target.move_to(target_exiled)
            for card in target_field:
                card.effect(step.exile, card)
def Alien_Abduction():
    return Tactic(ID.futuristic, "Alien Abduction", rare.starter, 3, "Last chance, Send an opposing player to its hand", effect_alien_abduction, [key.last_chance], legal_target=target_in("Opposing Field"))

def effect_lost_aliens(step_given, itself):
    other_player = "Player 2" if itself.owner == "Player 1" else "Player 1"
    for n in range(5 - len(itself.Game.dict_players_places[itself.owner]["Friendly Field"])):
        itself.Game.summon(itself.owner, Alien(), position=pos.attack)
    for n in range(5 - len(itself.Game.dict_players_places[other_player]["Friendly Field"])):
        itself.Game.summon(other_player, Alien(), position=pos.attack)
def Lost_Aliens():
    return Tactic(ID.futuristic, "Lost Aliens", rare.starter, 4, "Fill remaining spaces on both fields by summoning 1;1 Aliens (ATK)", effect_lost_aliens, [])

def effect_satellite_strike(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
    to_remove = []
    for card in target_field:
        if card.position == pos.defense:
            to_remove.append(card)
    itself.Game.injure_step(to_remove)
def Satellite_Strike():
    return Tactic(ID.futuristic, "Satellite Strike", rare.starter, 5, "Injure all opposing players in defense position", effect_satellite_strike, [])

# GEARS ###################################################################################

def Pocket_Zapper():
    return Gear(ID.futuristic, "Pocket Zapper", rare.substitute, 1, 0, 0, "Gives -1;-1 to an enemy player at the end of your turn", [key.give_m1_m1])

def Thundertroner():
    return Gear(ID.futuristic, "Thundertroner", rare.substitute, 3, 1, 1, "Gives -1;-1 to all enemy players at the end of your turn", [key.give_m1_m1_all])

dict_futuristic["Shrinker"] = Shrinker
dict_futuristic["Acid Blob"] = Acid_Blob
dict_futuristic["Friendly Robot"] = Friendly_Robot
dict_futuristic["Robot"] = Robot
dict_futuristic["Giant Metal Robot"] = Giant_Metal_Robot
dict_futuristic["Sentient Barrier"] = Sentient_Barrier
dict_futuristic["King Blobst III"] = King_Blobst_III
dict_futuristic["Napping Martian"] = Napping_Martian
dict_futuristic["Alien"] = Alien
dict_futuristic["Supercomputer"] = Supercomputer
dict_futuristic["General Bzorg"] = General_Bzorg
dict_futuristic["Small Vacuum"] = Small_Vacuum
dict_futuristic["Sentient Bomb"] = Sentient_Bomb
dict_futuristic["Nuclear Bomb"] = Nuclear_Bomb
dict_futuristic["Time Rewind"] = Time_Rewind
dict_futuristic["Reprogram"] = Reprogram
dict_futuristic["Mini Disintegration"] = Mini_Disintegration
dict_futuristic["Electrotrap"] = Electrotrap
dict_futuristic["Laser Beam"] = Laser_Beam
dict_futuristic["Lightning Barrage"] = Lightning_Barrage
dict_futuristic["Bzzzt"] = Bzzzt
dict_futuristic["Alien Abduction"] = Alien_Abduction
dict_futuristic["Lost Aliens"] = Lost_Aliens
dict_futuristic["Satellite Strike"] = Satellite_Strike
dict_futuristic["Pocket Zapper"] = Pocket_Zapper
dict_futuristic["Thundertroner"] = Thundertroner

############################################################################################
# MONSTRUOUS
############################################################################################

# PLAYERS ##################################################################################

def effect_two_sided_amalgam(step_given, itself):
    if step_given == step.injury:
        itself.Game.summon(itself.owner, Other_Side(), position=pos.defense)
    check_keywords(step_given, itself)
def Two_Sided_Amalgam():
    return Player(ID.monstrous, "Two-Sided Amalgam", rare.substitute, 2, 2, 0, "Injury: Summon a 0;2 Other Side (DEF)", effect_two_sided_amalgam, [])

def effect_other_side(step_given, itself):
    check_keywords(step_given, itself)
def Other_Side():
    return Player(ID.monstrous, "Other Side", rare.substitute, 2, 0, 2, "", effect_other_side, [])

def zombie_to_hand(itself, next_zombie):
    """Injury of the zombie line: puts a new, weaker zombie in its owner's hand (exiled if the hand is full)."""
    target_hand = itself.Game.dict_players_places[itself.owner]["Friendly Hand"]
    target_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
    target_exiled = itself.Game.dict_players_places[itself.owner]["Friendly Exile"]
    card = next_zombie()
    itself.Game.add_card_in_holder(card, itself.owner)
    if len(target_hand) < 7:
        card.move_to(target_hand)
    else:
        card.move_to(target_exiled)
        for card_field in target_field:
            card_field.effect(step.exile, card_field)

def effect_tenacious_zombie(step_given, itself):
    if step_given == step.injury:
        zombie_to_hand(itself, Average_Zombie)
    check_keywords(step_given, itself)
def Tenacious_Zombie():
    return Player(ID.monstrous, "Tenacious Zombie", rare.substitute, 1, 1, 0, "Injury: Put a 1;0 Average Zombie in your hand", effect_tenacious_zombie, [])

def effect_average_zombie(step_given, itself):
    if step_given == step.injury:
        zombie_to_hand(itself, Limping_Zombie)
    check_keywords(step_given, itself)
def Average_Zombie():
    return Player(ID.monstrous, "Average Zombie", rare.substitute, 1, 1, 0, "Injury: Put a 1;0 Limping Zombie in your hand", effect_average_zombie, [])

def effect_limping_zombie(step_given, itself):
    check_keywords(step_given, itself)
def Limping_Zombie():
    return Player(ID.monstrous, "Limping Zombie", rare.substitute, 1, 1, 0, "", effect_limping_zombie, [])

def effect_lord_demonos(step_given, itself):
    if step_given == step.entrance:
        target_exiled = itself.Game.dict_players_places[itself.owner]["Friendly Exile"]
        target_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
        target_hand = itself.Game.dict_players_places[itself.owner]["Friendly Hand"]
        # Lord Demonos can't be chosen
        playable_exiled = [card for card in target_exiled if card.name != "Lord Demonos"]
        picked = target_exiled.pick_cards(itself, 5, playable_exiled)
        for target in itself.Game.play_in_order(itself, picked, target_exiled):
            if target.type == "PLAYER":
                if target.attack >= target.defense:
                    target.play_effect(pos.attack)
                else:
                    target.play_effect(pos.defense)
            else:
                target.play_effect()
        for card in list(target_hand):  # a copy: moving cards out of the list being looped over skips every other one
            card.move_to(target_exiled)
            for card_field in target_field:
                card_field.effect(step.exile, card_field)
    check_keywords(step_given, itself)
def Lord_Demonos():
    return Player(ID.monstrous, "Lord Demonos", rare.star, 6, 3, 3, "Entrance: Play 5 cards you exiled this game (not Lord Demonos), then exile your hand", effect_lord_demonos, [])

def effect_clever_satyr(step_given, itself):
    if step_given == step.entrance:
        target_hand = itself.Game.dict_players_places[itself.owner]["Friendly Hand"]
        target_hand.exile(itself)
    check_keywords(step_given, itself)
def Clever_Satyr():
    return Player(ID.monstrous, "Clever Satyr", rare.substitute, 2, 3, 3, "Entrance: Exile a card from your hand", effect_clever_satyr, [])

def effect_ritualist(step_given, itself):
    if step_given == step.entrance:
        target_exiled = itself.Game.dict_players_places[itself.owner]["Friendly Exile"]
        own_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
        other_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
        if (len(own_field) + len(other_field)) > 1:
            target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Friendly Field", "Opposing Field"], True, message=f"Choose the player, from either team, that gets -{len(target_exiled)};-{len(target_exiled)} (number of cards in your exile)", card=itself)
            target = itself.Game.dict_players_places[itself.owner][target_place][target_number]
            target.give_stats(-len(target_exiled), -len(target_exiled))
            if target.should_die():
                itself.Game.injure_step([target])
    check_keywords(step_given, itself)
def Ritualist():
    return Player(ID.monstrous, "Ritualist", rare.starter, 4, 3, 4, "Entrance: Give -1;-1 to a player for each card in your exiled pile", effect_ritualist, [])

def effect_dracola(step_given, itself):
    if step_given == step.entrance:
        target_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
        to_remove = [card for card in target_field if not card == itself]
        itself.Game.injure_step(to_remove)
        if len(to_remove) >= 2:
            itself.Game.score_goal(itself.owner)
    check_keywords(step_given, itself)
def Dracola():
    return Player(ID.monstrous, "Dracola", rare.star, 5, 2, 2, "Entrance: Injure all friendly players. If at least 2 were injured, score 1 goal", effect_dracola, [])

def effect_hungry_vampire(step_given, itself):
    if step_given == step.injured_opponent:
        target_deck = itself.Game.dict_players_places[itself.owner]["Friendly Deck"]
        target_deck.draw()
    check_keywords(step_given, itself)
def Hungry_Vampire():
    return Player(ID.monstrous, "Hungry Vampire", rare.substitute, 3, 1, 1, "When an opposing player is injured, draw a card", effect_hungry_vampire, [])

def effect_blood_sucker(step_given, itself):
    if step_given == step.injured_opponent:
        itself.give_stats(1, 1)
    check_keywords(step_given, itself)
def Blood_Sucker():
    return Player(ID.monstrous, "Blood Sucker", rare.substitute, 2, 1, 1, "When an opposing player is injured, gain +1;+1", effect_blood_sucker, [])

def effect_living_corpse(step_given, itself):
    target_bench = itself.Game.dict_players_places[itself.owner]["Friendly Bench"]
    if step_given == step.injury:
        itself.move_to(target_bench)
    check_keywords(step_given, itself)
def Living_Corpse():
    return Player(ID.monstrous, "Living Corpse", rare.substitute, 3, 1, 1, "Injury: Return this player to the bench", effect_living_corpse, [])

def effect_bodybuilder_vampire(step_given, itself):
    if step_given == step.entrance:
        target_hospital = itself.Game.dict_players_places[itself.owner]["Opposing Hospital"]
        self_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
        other_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
        if (len(self_field) + len(other_field)) > 1:
            target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Friendly Field", "Opposing Field"], True, message=f"Choose the player, from either team, that gets -{len(target_hospital)};-{len(target_hospital)} (number of players in the opposing hospital)", card=itself)
            target = itself.Game.dict_players_places[itself.owner][target_place][target_number]
            target.give_stats(-len(target_hospital), -len(target_hospital))
            if target.should_die():
                itself.Game.injure_step([target])
    check_keywords(step_given, itself)
def Bodybuilder_Vampire():
    return Player(ID.monstrous, "Bodybuilder Vampire", rare.starter, 5, 4, 4, "Entrance: Give -1;-1 to a player for each player in the opposing hospital", effect_bodybuilder_vampire, [])

def effect_accounting_imp(step_given, itself):
    if step_given == step.exile:
        target_deck = itself.Game.dict_players_places[itself.owner]["Friendly Deck"]
        target_deck.draw()
    check_keywords(step_given, itself)
def Accounting_Imp():
    return Player(ID.monstrous, "Accounting Imp", rare.substitute, 3, 1, 1, "When one of your cards are exiled, draw a card", effect_accounting_imp, [])

def effect_poltergeist(step_given, itself):
    check_keywords(step_given, itself)
def Poltergeist():
    return Player(ID.monstrous, "Poltergeist", rare.substitute, 4, 4, 4, "Speed, Flying", effect_poltergeist, [key.flying, key.speed])

def effect_unsummoner(step_given, itself):
    if step_given == step.entrance:
        target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
        target_exiled = itself.Game.dict_players_places[itself.owner]["Opposing Exile"]
        if len(target_field) > 0:
            target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Opposing Field"], True, message="Choose the opposing player to exile", card=itself)
            target = target_field[target_number]
            target.remove_gear()
            target.keywords = target.init_keywords
            target.reset()
            target.move_to(target_exiled)
            for card in target_field:
                card.effect(step.exile, card)
        check_keywords(step_given, itself)
def Unsummoner():
    return Player(ID.monstrous, "Unsummoner", rare.substitute, 6, 3, 3, "Exile an opposing player", effect_unsummoner, [])

def effect_cannibal_ghoul(step_given, itself):
    if step_given == step.entrance:
        target_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
        to_remove = []
        for card in target_field:
            if not card == itself:
                itself.give_stats(card.attack, card.defense)
                to_remove.append(card)
        itself.Game.injure_step(to_remove)
    check_keywords(step_given, itself)
def Cannibal_Ghoul():
    return Player(ID.monstrous, "Cannibal Ghoul", rare.starter, 3, 2, 2, "Entrance: Gain the stats of all friendly players, then injure them", effect_cannibal_ghoul, [])

def effect_the_soulglomeration(step_given, itself):
    if step_given == step.gained_stat or step_given == step.lost_stat:
        itself.init_attack = max(itself.init_attack, itself.attack)
        itself.init_defense = max(itself.init_defense, itself.defense)
    if step_given == step.injury:
        target_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
        for card in target_field:
            if not card == itself:
                card.give_stats(itself.init_attack, itself.init_defense)
    check_keywords(step_given, itself)
def The_Soulglomeration():
    return Player(ID.monstrous, "The Soulglomeration", rare.star, 5, 2, 2, "Your initial stats change to the highest stats you have reached, Injury: Give your initial stats to all friendly players", effect_the_soulglomeration, [])

# TACTICS #################################################################################

def effect_actually_fine(step_given, itself):
    target_hospital = itself.Game.dict_players_places[itself.owner]["Friendly Hospital"]
    target_bench = itself.Game.dict_players_places[itself.owner]["Friendly Bench"]
    if len(target_hospital) == 0:
        return
    if itself.Game.active_player == itself.owner:
        if len(target_hospital) > 0:
            n_target = target_hospital.ask_card(itself, "Choose the player that returns to your bench with -1;-1")
    else:
        if len(target_hospital) > 0:
            n_target = random.randint(0, len(target_hospital) - 1)
    target = target_hospital[n_target]
    target.move_to(target_bench)
    target.give_stats(-1, -1)
def Actually_Fine():
    return Tactic(ID.monstrous, "Actually Fine", rare.starter, 3, "Return a player from your hospital to your bench, give it -1;-1", effect_actually_fine, [], legal_target=target_in("Friendly Hospital")) 

def effect_floor_is_lava(step_given, itself):
    to_remove = []
    for card in itself.Game.dict_players_places[itself.owner]["Friendly Field"]:
        if card.attack <= 1 or card.defense <= 1:
            to_remove.append(card)
    for card in itself.Game.dict_players_places[itself.owner]["Opposing Field"]:
        if card.attack <= 1 or card.defense <= 1:
            to_remove.append(card)
    itself.Game.injure_step(to_remove)
def Floor_Is_Lava():
    return Tactic(ID.monstrous, "Floor Is Lava", rare.starter,  3, "Last chance, Injure all players with either stat at 1 or less", effect_floor_is_lava, [key.last_chance])

def effect_sketchy_miracle(step_given, itself):
    target_hospital = itself.Game.dict_players_places[itself.owner]["Friendly Hospital"]
    current_thinking = itself.Game.thinking[itself.owner][0]
    playable_target_hospital = [card for card in target_hospital if card.cost <= current_thinking]
    if len(playable_target_hospital) == 0:
        itself.Game.notify(itself.owner, f"Sketchy Miracle: no player in your hospital costs {current_thinking} or less, so nothing is played (your thinking is still lost)")
        itself.Game.thinking[itself.owner][0] = 0
        itself.Game.send_thinking(itself.owner)
        return
    if itself.Game.active_player == itself.owner:
        if len(playable_target_hospital) > 0:
            played = False
            while not played:
                n_target = target_hospital.ask_card(itself, f"Choose a player costing {current_thinking} or less to play", playable_target_hospital)
                target = target_hospital[n_target]
                if target.cost <= current_thinking:
                    played = True
    else:
        if len(playable_target_hospital) > 0:
            played = False
            while not played:
                n_target = random.randint(0, len(target_hospital) - 1)
                target = target_hospital[n_target]
                if target.cost <= current_thinking:
                    played = True
    if target.attack >= target.defense:
        target.play_effect(pos.attack)
    else:
        target.play_effect(pos.defense)
    itself.Game.thinking[itself.owner][0] = 0
    itself.Game.send_thinking(itself.owner)
def Sketchy_Miracle():
    return Tactic(ID.monstrous, "Sketchy Miracle", rare.substitute, 1, "Lose all your thinking, then play a player from your hospital that costs less", effect_sketchy_miracle, [], legal_target=sketchy_miracle_target)

def effect_soul_fog(step_given, itself):
    target_hand = itself.Game.dict_players_places[itself.owner]["Friendly Hand"]
    target_exiled = itself.Game.dict_players_places[itself.owner]["Friendly Exile"]
    target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
    self_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
    to_exile = []
    done = False
    while not done:
        target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Friendly Hand"], button=f"Exile {len(to_exile)} card(s)",
                                                                 card=itself,
                                                                 message=f"Click the cards of your hand to exile (again to unselect). Now: {len(to_exile)} selected, all opposing players get -{len(to_exile) + 1};-{len(to_exile) + 1}. Then click \"Exile {len(to_exile)} card(s)\"")
        if target_place != "Infos":
            target_card = target_hand[target_number]
            if not target_card in to_exile:
                to_exile.append(target_card)
                target_card.change_position(pos.highlighted)
            else:
                to_exile.remove(target_card)
                target_card.change_position(pos.none)
        else:
            done = True
    n_cards_exiled = len(to_exile)
    for card in to_exile:
        card.move_to(target_exiled)
        for card_field in self_field:
            card_field.effect(step.exile, card_field)
    to_remove = []
    for card in target_field:
        card.give_stats(-(n_cards_exiled + 1), -(n_cards_exiled + 1))
        if card.should_die():
            to_remove.append(card)
    itself.Game.injure_step(to_remove)
def Soul_Fog():
    return Tactic(ID.monstrous, "Soul Fog", rare.starter, 2, "Exile X cards and deal -(X+1)/-(X+1) to all opposing players", effect_soul_fog, [])

def effect_rise_of_the_deads(step_given, itself):
    target_hospital = itself.Game.dict_players_places[itself.owner]["Friendly Hospital"]
    picked = target_hospital.pick_cards(itself, 5)
    for target in itself.Game.play_in_order(itself, picked, target_hospital):
        if target.attack >= target.defense:
            target.play_effect(pos.attack)
        else:
            target.play_effect(pos.defense)
def Rise_of_the_Deads():
    return Tactic(ID.monstrous, "Rise Of The Deads", rare.star, 8, "Play 5 players from your hospital", effect_rise_of_the_deads, [], legal_target=target_in("Friendly Hospital"))

def effect_small_sacrifice(step_given, itself):
    self_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
    other_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
    if len(self_field) > 0 and len(other_field) > 0:
        to_remove = []
        target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Friendly Field"], True, message="First, choose your player to injure (an opposing one comes next)", card=itself)
        self_target = self_field[target_number]
        self_target.change_position(pos.highlighted)
        target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Opposing Field"], True, message=f"Now choose the opposing player to injure along with {self_target.name}", card=itself)
        other_target = other_field[target_number]
        to_remove.append(self_target)
        to_remove.append(other_target)
        itself.Game.injure_step(to_remove)
def Small_Sacrifice():
    return Tactic(ID.monstrous, "Small Sacrifice", rare.substitute, 3, "Last chance, Injure a friendly (chosen first) and opposing player (both must happen)", effect_small_sacrifice, [key.last_chance], legal_target=target_on_both_fields)

def effect_thin_dirt(step_given, itself):
    for n in range(3):
        itself.Game.summon(itself.owner, Tenacious_Zombie(), position=pos.attack)
def Thin_Dirt():
    return Tactic(ID.monstrous, "Thin Dirt", rare.starter, 3, "Summon 3 1;0 Tenacious Zombies (ATK)", effect_thin_dirt, [])

# GEARS ###################################################################################

def Dark_Volume():
    return Gear(ID.monstrous, "Dark Volume", rare.starter, 2, 1, 1, "Gain +1;+1 when you exile a card", [key.gain_p1_p1_exiled])

def Second_Heart():
    return Gear(ID.monstrous, "Second Heart", rare.substitute, 2, 0, 0, "Injury: Return this player to your bench as a 2;2", [key.resurrect])

dict_monstrous["Two-Sided Amalgam"] = Two_Sided_Amalgam
dict_monstrous["Other Side"] = Other_Side
dict_monstrous["Tenacious Zombie"] = Tenacious_Zombie
dict_monstrous["Average Zombie"] = Average_Zombie
dict_monstrous["Limping Zombie"] = Limping_Zombie
dict_monstrous["Lord Demonos"] = Lord_Demonos
dict_monstrous["Clever Satyr"] = Clever_Satyr
dict_monstrous["Ritualist"] = Ritualist
dict_monstrous["Dracola"] = Dracola
dict_monstrous["Hungry Vampire"] = Hungry_Vampire
dict_monstrous["Blood Sucker"] = Blood_Sucker
dict_monstrous["Living Corpse"] = Living_Corpse
dict_monstrous["Bodybuilder Vampire"] = Bodybuilder_Vampire
dict_monstrous["Accounting Imp"] = Accounting_Imp
dict_monstrous["Poltergeist"] = Poltergeist
dict_monstrous["Unsummoner"] = Unsummoner
dict_monstrous["Cannibal Ghoul"] = Cannibal_Ghoul
dict_monstrous["The Soulglomeration"] = The_Soulglomeration
dict_monstrous["Actually Fine"] = Actually_Fine
dict_monstrous["Floor Is Lava"] = Floor_Is_Lava
dict_monstrous["Sketchy Miracle"] = Sketchy_Miracle
dict_monstrous["Soul Fog"] = Soul_Fog
dict_monstrous["Rise Of The Deads"] = Rise_of_the_Deads
dict_monstrous["Small Sacrifice"] = Small_Sacrifice
dict_monstrous["Thin Dirt"] = Thin_Dirt
dict_monstrous["Dark Volume"] = Dark_Volume
dict_monstrous["Second Heart"] = Second_Heart

############################################################################################

def check_keywords(step_given, card):
    Game = card.Game
    field_side_card = Game.dict_players_places[card.owner]["Friendly Field"]
    field_against_card = Game.dict_players_places[card.owner]["Opposing Field"]
    deck_side_card = Game.dict_players_places[card.owner]["Friendly Deck"]
    deck_against_card = Game.dict_players_places[card.owner]["Opposing Deck"]
    hand_side_card = Game.dict_players_places[card.owner]["Friendly Hand"]
    hand_against_card = Game.dict_players_places[card.owner]["Opposing Hand"]
    bench_side_card = Game.dict_players_places[card.owner]["Friendly Bench"]
    bench_against_card = Game.dict_players_places[card.owner]["Opposing Bench"]
    if key.draw_end_turn in card.all_keywords() and step_given == step.end_turn:
        deck_side_card.draw()
    if key.draw_goal in card.all_keywords() and step_given == step.goal_scored:
        deck_side_card.draw()
    if key.draw_stat_reduced in card.all_keywords() and step_given == step.lost_stat:
        deck_side_card.draw()
    if key.summon_snake in card.all_keywords() and step_given == step.end_turn:
        Game.summon(card.owner, Snake(), position=pos.attack)
    if key.give_m1_m1 in card.all_keywords() and step_given == step.end_turn:
        if len(field_against_card) > 0:
            target = field_against_card[random.randint(0, len(field_against_card) - 1)]
            target.give_stats(-1, -1)
            if target.should_die():
                Game.injure_step([target])
    if key.give_m1_m1_all in card.all_keywords() and step_given == step.end_turn:
        to_remove = []
        for target in field_against_card:
            target.give_stats(-1, -1)
            if target.should_die():
                to_remove.append(target)
        Game.injure_step(to_remove)
    if key.give_p1_p1 in card.all_keywords() and step_given == step.end_turn:
        if len(field_side_card) > 0:
            target = field_side_card[random.randint(0, len(field_side_card) - 1)]
            target.give_stats(1, 1)
    if key.gain_0_p1_when_defends in card.all_keywords() and step_given == step.defended:
        card.give_stats(0, 1)
    if key.summon_goblin in card.all_keywords() and step_given == step.injury:
        Game.summon(card.owner, Goblin(), position=pos.defense)
    if key.resurrect in card.all_keywords() and step_given == step.injury:
        card.move_to(bench_side_card)
        card.give_stats(2 - card.attack, 2 - card.defense)
    if key.gain_p1_p1_exiled in card.all_keywords() and step_given == step.exile:
        card.give_stats(1, 1)
    if key.set_max_stats in card.all_keywords() and step_given == step.end_turn:
        max_attack = 0
        max_defense = 0
        for card_field in field_side_card:
            max_attack = max(max_attack, card_field.attack)
            max_defense = max(max_defense, card_field.defense)
        for card_field in field_against_card:
            max_attack = max(max_attack, card_field.attack)
            max_defense = max(max_defense, card_field.defense)
        card.give_stats(max_attack - card.attack, max_defense - card.defense)
    if key.give_stat_when_injured in card.all_keywords() and step_given == step.injury:
        # The card's own stats are already reset here: use those it had when it was injured
        position_stat, other_stat = card.stats_when_injured
        if position_stat <= 0 and other_stat > 0:
            for card_field in field_side_card:
                card_field.give_stats(other_stat, other_stat)
