from card_classes import Player, Gear, Tactic
from tools import *

dict_wildlife = {}
dict_historical = {}
dict_fantasy = {}
dict_futuristic = {}
dict_monstrous = {}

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
        max_cost_friendly = max([card.cost.get() for card in itself.Game.dict_players_places[itself.owner]["Friendly Field"] if not card == itself])
        max_cost_opposing = max([card.cost.get() for card in itself.Game.dict_players_places[itself.owner]["Opposing Field"] if not card == itself])
        if itself.cost.get() > max(max_cost_friendly, max_cost_opposing):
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
    if step_given == step.injured_friend or step_given == step.injured_opponent:
        itself.give_stats(1, 1)
    check_keywords(step_given, itself)
def Necrophagous_Swarm():
    return Player(ID.wildlife, "Necrophagous Swarm", rare.star, 3, 1, 1, "When a player is injured, gain +1;+1", effect_necrophagous_swarm, [])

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
        target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Opposing Field"], True)
        target = target_field[target_number]
        target.give_stats(0, -3)
        if target.should_die():
            itself.Game.injure_step([target])
def Intimidation():
    return Tactic(ID.wildlife, "Intimidation", rare.starter, 2, "Last chance, Give 0;-3 to an opposing player", effect_intimidation, [key.last_chance])

def effect_fox_brilliance(step_given, itself):
    itself.Game.two_goals[itself.owner] = True
def Fox_Brilliance():
    return Tactic(ID.wildlife, "Fox Brilliance", rare.starter, 3, "When you score this round, score 2 goals", effect_fox_brilliance, [])

def effect_final_charge(step_given, itself):
    target_field = itself.Game.dict_players_places[itself.owner]["Friendly Field"]
    for card in target_field:
        card.give_stats(3, 0)
    itself.Game.only_highest_attack = True
    itself.Game.two_goals[itself.owner] = True
def Final_Charge():
    return Tactic(ID.wildlife, "Final Charge", rare.star, 7, "Last chance, Give your players +3;0, only the highest attack scores this round, for 2 goals", effect_final_charge, [key.last_chance])

def effect_maternal_scream(step_given, itself):
    target_deck = itself.Game.dict_players_places[itself.owner]["Friendly Deck"]
    n_1_drop = len([card for card in target_deck if (card.cost == 1 and card.type == typecard.player)])
    cards_drawn = []
    while len(cards_drawn) < min(n_1_drop, 2):
        card = target_deck[0]
        if (card.cost.get() == 1 and card.type == typecard.player and not card in cards_drawn):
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
        own_target_place, own_target_number = itself.Game.ask_for_target(itself.owner, ["Friendly Field"], True)
        own_target = friendly_field[own_target_number]
        position_return = own_target.position
        own_target.change_position(pos.highlighted)
        other_target_place, other_target_number = itself.Game.ask_for_target(itself.owner, ["Opposing Field"], True)
        other_target = opposing_field[other_target_number]
        own_target.change_position(position_return)
        other_target.give_stats(-own_target.attack, -own_target.attack)
        if other_target.should_die():
            itself.Game.injure_step([other_target])
def Jump_Attack():
    return Tactic(ID.wildlife, "Jump Attack", rare.substitute, 1, "Choose of of your players, with ATK=X, give -X;-X to an opposing player", effect_jump_attack, [])

# GEARS ###################################################################################

def Metal_Claw():
    return Gear(ID.wildlife, "Metal Claw", rare.substitute, 2, 2, 0, "Last chance", [key.last_chance])

def Sixth_Sense():
    return Gear(ID.wildlife, "Sixth Sense", rare.substitute, 1, 0, 1, "When you score a goal, draw a card", [key.draw_goal])

dict_wildlife["Cool Ant"] = Cool_Ant
dict_wildlife["Wild Boar"] = Wild_Boar
dict_wildlife["Starving Heya"] = Starving_Heya
dict_wildlife["Pack Hyena"] = Pack_Hyena
dict_wildlife["Queen Bee"] = Queen_Bee
dict_wildlife["Raging Badger"] = Raging_Badger
dict_wildlife["Angry Rhino"] = Angry_Rhino
dict_wildlife["Fish Out Of Water"] = Fish_Out_Of_Water
dict_wildlife["Quiet Chameleon"] = Quiet_Chameleon
dict_wildlife["Locusa Empressa"] = Locusa_Empressa
dict_wildlife["Hungry Vulture"] = Hungry_Vulture
dict_wildlife["Proud Lynx"] = Proud_Lynx
dict_wildlife["Baby Orca"] = Baby_Orca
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
        target_hand.exile()
    check_keywords(step_given, itself)
def Greedy_Pirate():
    return Player(ID.historical, "Greedy Pirate", rare.substitute, 1, 1, 1, "Entrance: Draw a card, then exile a card", effect_greedy_pirate, [])

def effect_yoga_ninja(step_given, itself):
    if step_given == step.entrance:
        target_field = itself.Game.dict_players_places[itself.owner]["Opposing Field"]
        if (len(target_field) > 0):
            target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Opposing Field"], True)
            target = target_field[target_number]
            if target.position == pos.attack:
                target.change_position(pos.defense)
            elif target.position == pos.defense:
                target.change_position(pos.attack)
            if target.should_die():
                itself.Game.injure_step([target])
    check_keywords(step_given, itself)
def Yoga_Ninja():
    return Player(ID.historical, "Yoga Ninja", rare.substitute, 2, 2, 2, "Entrance: Change an opposing player's position", effect_yoga_ninja, [])

def effect_fancy_merchant(step_given, itself, game):
    if step_given == step.end_turn:
        if itself.gear != None:
            itself.give_stats(1, 1)
    check_keywords(step_given, itself, game)
def Fancy_Merchant():
    return Player(ID.historical, "Fancy Merchant", rare.substitute, 2, 2, 2, "At the end of your turn, if it has a gear equipped, gain +1;+1", effect_fancy_merchant, [])

def effect_nepolaon(step_given, itself):
    if step_given == step.entrance:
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
            target_place, target_number = itself.Game.ask_for_target(itself.owner, ["Opposing Field"], True)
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
                card.tired = False
            itself.Game.send(itself.Game.active_player, {"action": "activate_all"})
            itself.Game.thinking[itself.owner][0] = itself.Game.round + itself.Game.bonus_thinking[itself.owner]
            itself.Game.thinking[itself.owner][1] = itself.Game.round + itself.Game.bonus_thinking[itself.owner]
            itself.Game.send(itself.owner, {"action": "update_thinking", "thinking": itself.Game.thinking[itself.owner]})
    check_keywords(step_given, itself)
def Last_Emperor():
    return Player(ID.historical, "Last Emperor", rare.star, 10, 5, 5, "Entrance: If you are losing, start a new turn", effect_last_emperor, [])

def effect_boarding_corsair(step_given, itself):
    if step_given == step.end_round:
        itself.Game.injure_step([itself])
    check_keywords(step_given, itself)
def Boarding_Corsair():
    return Player(ID.historical, "Boarding Corsair", rare.substitute, 1, 2, 1, "Speed, Flying, Destroy Boarding Corsair at the end of this round", effect_boarding_corsair, [key.speed, key.flying])            
           

dict_historical["Greedy Pirate"] = Greedy_Pirate
dict_historical["Yoga Ninja"] = Yoga_Ninja
dict_historical["Fancy Merchant"] = Fancy_Merchant
dict_historical["Nepolaon"] = Nepolaon
dict_historical["Lead General"] = Lead_General
dict_historical["Zealous Monk"] = Zealous_Monk
dict_historical["Philosopher"] = Philosopher
dict_historical["Old Archer"] = Old_Archer
dict_historical["Stinking Neanderthal"] = Stinking_Neanderthal
dict_historical["Fire Juggler"] = Fire_Juggler
dict_historical["Last Emperor"] = Last_Emperor
dict_historical["Boarding Corsair"] = Boarding_Corsair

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
        card.give_stats(2 - card.attack.get(), 2 - card.defense.get())
    if key.gain_p1_p1_exiled in card.all_keywords() and step_given == step.exile:
        card.give_stats(1, 1)
    if key.set_max_stats in card.all_keywords() and step_given == step.end_turn:
        max_attack = 0
        max_defense = 0
        for card_field in field_side_card:
            max_attack = max(max_attack, card_field.attack.get())
            max_defense = max(max_defense, card_field.defense.get())
        for card_field in field_against_card:
            max_attack = max(max_attack, card_field.attack.get())
            max_defense = max(max_defense, card_field.defense.get())
        card.give_stats(max_attack - card.attack.get(), max_defense - card.defense.get())
