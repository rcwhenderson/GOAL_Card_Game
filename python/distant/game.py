import json
import itertools
import threading
import random
from places import Place, Deck
import numpy as np
from decks import RESULTS_FILE
from tools import step, pos, key, typecard, LAST_ROUND, LAST_TACTIC
from define_cards import dict_fantasy, dict_futuristic, dict_historical, dict_monstrous, dict_wildlife
ANSWERS = {"target", "chose_card_to_play"}  # actions that answer a question of the game
# Messages that show an effect doing something, unlike those that only ask or explain
VISIBLE_RESULTS = {"give_stats", "injured", "fly", "create", "remove", "draw", "change_position", "change_cost", "update_thinking", "update_score"}
dict_all = {**dict_fantasy, **dict_futuristic, **dict_historical, **dict_monstrous, **dict_wildlife}

class GOALGame:
    def __init__(self):
        self.started = False
        self.game_over = False
        self.in_mulligan = False
        self.mulligan_done = {"Player 1": False, "Player 2": False}
        self.notice_sent = False  # a message the next hint must not replace
        self.deck_names = {"Player 1": "", "Player 2": ""}
        self.pending_position = {"Player 1": None, "Player 2": None}  # card waiting for its position
        self.dict_addr = {}
        self.dict_queues = {}
        self.holder = []
        self.targets = np.array([["", 0]] * 100000, dtype=object)
        self.answer_arrived = threading.Condition()  # notified when a client answers a target or card choice
        self.tags = itertools.count()  # both players can be asked for a target at the same time
        self.dict_card_choices = {"Lord Demonos": [], "Actually Fine": [], "Sketchy Miracle": [], "Rise Of The Deads": []}
        self.play_queues = []  # what play_in_order is doing, e.g. "card 2 of 5", the last one being the current one
        self.summoning = False
        self.running_effects = []  # [player card, whether it was shown], the last one being called by those before
        self.create_places()

    def add_card_in_holder(self, card, owner):
        card.owner = owner
        self.holder.append(card)
        card.add_to_game(self)
        card.holder_number = len(self.holder) - 1

    def create_places(self):
        self.P1_Field = Place(self, "P1 Field", "Player 1")
        self.P2_Field = Place(self, "P2 Field", "Player 2")
        self.P1_Hand = Place(self, "P1 Hand", "Player 1")
        self.P2_Hand = Place(self, "P2 Hand", "Player 2")
        self.P1_Bench = Place(self, "P1 Bench", "Player 1")
        self.P2_Bench = Place(self, "P2 Bench", "Player 2")
        self.P1_Hospital = Place(self, "P1 Hospital", "Player 1")
        self.P2_Hospital = Place(self, "P2 Hospital", "Player 2")
        self.P1_Deck = Deck(self, "P1 Deck", "Player 1", [])
        self.P2_Deck = Deck(self, "P2 Deck", "Player 2", [])
        self.P1_Exile = Place(self, "P1 Exile", "Player 1")
        self.P2_Exile = Place(self, "P2 Exile", "Player 2")
        # Cards both players can see in the piles, as they were last sent
        self.piles_sent = {pile: [] for pile in (self.P1_Bench, self.P2_Bench, self.P1_Hospital, self.P2_Hospital, self.P1_Exile, self.P2_Exile)}
        self.piles_lock = threading.Lock()
        self.list_graphic_places = [self.P1_Field, self.P2_Field, self.P1_Hand, self.P2_Hand]
        self.place_mapping = {
            self.P1_Field: {"Player 1": "Friendly Field", "Player 2": "Opposing Field"},
            self.P2_Field: {"Player 1": "Opposing Field", "Player 2": "Friendly Field"},
            self.P1_Hand: {"Player 1": "Friendly Hand", "Player 2": "Opposing Hand"},
            self.P2_Hand: {"Player 1": "Opposing Hand", "Player 2": "Friendly Hand"},
            self.P1_Bench: {"Player 1": "Friendly Bench", "Player 2": "Opposing Bench"},
            self.P2_Bench: {"Player 1": "Opposing Bench", "Player 2": "Friendly Bench"},
            self.P1_Hospital: {"Player 1": "Friendly Hospital", "Player 2": "Opposing Hospital"},
            self.P2_Hospital: {"Player 1": "Opposing Hospital", "Player 2": "Friendly Hospital"},
            self.P1_Deck: {"Player 1": "Friendly Deck", "Player 2": "Opposing Deck"},
            self.P2_Deck: {"Player 1": "Opposing Deck", "Player 2": "Friendly Deck"},
            self.P1_Exile: {"Player 1": "Friendly Exile", "Player 2": "Opposing Exile"},
            self.P2_Exile: {"Player 1": "Opposing Exile", "Player 2": "Friendly Exile"},
        }
        self.dict_players_places = {
            "Player 1": {
            "Friendly Field": self.P1_Field,
            "Friendly Hand": self.P1_Hand,
            "Friendly Bench": self.P1_Bench,
            "Friendly Hospital": self.P1_Hospital,
            "Friendly Deck": self.P1_Deck,
            "Friendly Exile": self.P1_Exile,
            "Opposing Field": self.P2_Field,
            "Opposing Hand": self.P2_Hand,
            "Opposing Bench": self.P2_Bench,
            "Opposing Hospital": self.P2_Hospital,
            "Opposing Deck": self.P2_Deck,
            "Opposing Exile": self.P2_Exile,
            },
            "Player 2": {
            "Friendly Field": self.P2_Field,
            "Friendly Hand": self.P2_Hand,
            "Friendly Bench": self.P2_Bench,
            "Friendly Hospital": self.P2_Hospital,
            "Friendly Deck": self.P2_Deck,
            "Friendly Exile": self.P2_Exile,
            "Opposing Field": self.P1_Field,
            "Opposing Hand": self.P1_Hand,
            "Opposing Bench": self.P1_Bench,
            "Opposing Hospital": self.P1_Hospital,
            "Opposing Deck": self.P1_Deck,
            "Opposing Exile": self.P1_Exile,
            }
        }
    
    def show_running_effects(self):
        """Make the players whose effect is running glow, once per effect."""
        for running in self.running_effects:
            card, shown = running
            if shown:
                continue
            running[1] = True  # first, since it sends messages too
            for player in ("Player 1", "Player 2"):
                place = self.place_mapping.get(card.place, {}).get(player)
                if card.place in (self.P1_Field, self.P2_Field):
                    self.send(player, {"action": "effect", "place": place, "number": card.number})
                elif card.place in self.piles_sent:  # e.g. the effects of injuries start in the hospital
                    self.send(player, {"action": "effect", "place": place, "card": card.flying_data()})

    def send(self, player, instructions):
        if instructions["action"] in VISIBLE_RESULTS:
            self.show_running_effects()  # an effect is seen just before what it does
        print(f"Putting {instructions} in queue of {player}")
        self.dict_queues[self.dict_addr[player]].put(json.dumps(instructions))

    def send_thinking(self, player):
        """Show a player their current thinking (left / total)."""
        self.send(player, {"action": "update_thinking", "thinking": self.thinking[player]})

    def notify(self, player, text, card=None):
        """Send a message that stays on screen instead of the hint for the current action.
        card: the one it is about."""
        self.notice_sent = True
        self.send(player, {"action": "message", "text": text, "source": self.source_data(player, card)})

    def source_data(self, player, card):
        """What a client needs to show which card a message is about, and where it is if the player sees it."""
        if card is None:
            return None
        data = {"name": card.name, "ID": card.ID, "type": card.type, "owner": card.owner}
        if card.place in self.list_graphic_places and self.place_mapping[card.place][player] != "Opposing Hand":
            data["place"] = self.place_mapping[card.place][player]
            data["number"] = card.number
        return data

    def tell_both(self, player, own_text, opponent_text):
        """Add a line to the recent events of both players. own_text is for `player`."""
        self.send(player, {"action": "event", "text": own_text})
        self.send(self.other_player(player), {"action": "event", "text": opponent_text})

    def announce(self, card, on=None):
        """Tell both players that a card is played (on: the player wearing it, for a gear)."""
        if self.summoning:
            return  # created by the effect of a card that was already announced
        start = "Last chance: " if self.last_chance else ""
        end = f" on {on.name}" if on is not None else ""
        self.tell_both(card.owner, f"{start}You played {card.name}{end}", f"{start}Opponent played {card.name}{end}")

    def show_choosing(self, player, card):
        """Tell the opponent of `player` what they are waiting for."""
        other = self.other_player(player)
        self.send(other, {"action": "message", "text": f"Your opponent is making a choice for {card.name}...",
                          "source": self.source_data(other, card), "context": self.queue_context()})

    def show_choice_made(self, player):
        text = "The Last chance cards are being played..." if self.last_chance else "Opponent's turn..."
        self.send(self.other_player(player), {"action": "message", "text": text})

    def play_in_order(self, source, cards, place):
        """Go through the cards that the card `source` plays from a place, while the messages say
        which one it is. Skips those that the effect of a card played before has moved."""
        cards = list(cards)
        self.play_queues.append("")
        try:
            for n, card in enumerate(cards):
                if card.place != place:
                    continue
                coming = ", ".join(other.name for other in cards[n + 1:])
                self.play_queues[-1] = f"card {n + 1} of {len(cards)} played by {source.name}" + (f", next: {coming}" if coming else "")
                yield card
        finally:
            self.play_queues.pop()

    def queue_context(self):
        return self.play_queues[-1] if self.play_queues else ""

    def playable_cards(self, player):
        """The hand cards a player can pay for and that have a legal target, if they need one."""
        return [card for card in self.dict_players_places[player]["Friendly Hand"]
                if self.real_cost(player, card) <= self.thinking[player][0] and card.has_legal_target()]

    def send_deck_size(self, player, deck):
        self.send(player, {"action": "deck_size", "place": self.place_mapping[deck][player], "size": len(deck)})

    def place_changed(self, place):
        """Called when a card enters or leaves a place, to show what depends on it: the size of a
        deck, or the costs in the hand of a player whose field changed."""
        if place in (self.P1_Field, self.P2_Field):
            self.send_hand_costs(place.owner)
        if self.started and place in (self.P1_Deck, self.P2_Deck):  # not while the decks are being filled
            for player in ("Player 1", "Player 2"):
                self.send_deck_size(player, place)

    def send_hand_costs(self, player):
        """Show a player the cards of their hand whose real cost has changed, e.g. thanks to Toy Creator."""
        for card in self.dict_players_places[player]["Friendly Hand"]:
            cost = self.real_cost(player, card)
            if cost != card.shown_cost:
                card.shown_cost = cost
                self.send(player, {"action": "change_cost", "place": "Friendly Hand", "number": card.number, "new_cost": cost})

    def send_piles(self):
        """Show both players the benches, hospitals and exiles that are not like when they were last
        sent. Comparing them also finds the cards that changed (stats, text) without moving."""
        with self.piles_lock:  # both players can be asked for a target at the same time
            for pile in self.piles_sent:
                cards = [card.display_data() for card in pile]
                if cards != self.piles_sent[pile]:
                    self.piles_sent[pile] = cards
                    for player in ("Player 1", "Player 2"):
                        self.send(player, {"action": "pile", "place": self.place_mapping[pile][player], "list": cards})

    def send_playable(self, player):
        self.send(player, {"action": "playable", "numbers": [card.number for card in self.playable_cards(player)]})

    def hint(self, player):
        """What the active player can still do this turn."""
        field = self.dict_players_places[player]["Friendly Field"]
        if self.playable_cards(player):
            return "Want to play a card? Click on it!"
        targets = [card for card in self.dict_players_places[player]["Opposing Field"] if key.untargetable_combat not in card.all_keywords()]
        if targets and any(self.can_attack(card) for card in field):
            return "Don't forget to attack!"
        return "Not much left to do..."

    def send_card_update(self, card, message):
        """Send a change to a card to both players, for those who can see the card."""
        if card.place not in self.list_graphic_places:
            return
        for player in ("Player 1", "Player 2"):
            place_name = self.place_mapping[card.place][player]
            if place_name != "Opposing Hand":
                self.send(player, {**message, "place": place_name, "number": card.number})

    def send_cards_event(self, action, cards):
        """Tell both players that something happens to several cards at once (combat, injuries)."""
        cards = [card for card in cards if card.place in self.list_graphic_places]
        for player in ("Player 1", "Player 2"):
            visible = [{"place": self.place_mapping[card.place][player], "number": card.number} for card in cards
                       if self.place_mapping[card.place][player] != "Opposing Hand"]
            if visible:
                self.send(player, {"action": action, "cards": visible})

    def start_game(self, dict_addr, dict_queues):
        self.dict_addr = dict_addr
        self.dict_queues = dict_queues
        self.round = 0
        self.current_turn = "1st"
        self.thinking = {"Player 1": [0, 0], "Player 2": [0, 0]}
        self.bonus_thinking = {"Player 1": 0, "Player 2": 0}
        self.advanced_thinking = {"Player 1": 0, "Player 2": 0}
        self.score = {"Player 1": 0, "Player 2": 0}
        self.two_goals = {"Player 1": False, "Player 2": False}
        self.last_chance_card = {"Player 1": None, "Player 2": None}
        self.only_highest_attack = False
        self.force_random = False
        self.waiting_for_target = False
        self.no_cancel = False
        self.active_player = random.choice(["Player 1", "Player 2"])
        self.last_chance = False
        self.changed_position = False  # only one player can change position each turn
        self.n_cards_played_this_turn = 0
        for n in range(3):
            self.dict_players_places["Player 1"]["Friendly Deck"].draw()
            self.dict_players_places["Player 2"]["Friendly Deck"].draw()
        # Both coaches mulligan at the same time; the first round starts once both are done.
        self.in_mulligan = True
        self.mulligan_done = {"Player 1": False, "Player 2": False}
        for player in ("Player 1", "Player 2"):
            # Each coach sees 7 random cards of the opposing deck during the mulligan
            opposing_deck = self.dict_players_places[player]["Opposing Deck"]
            seen = random.sample(list(opposing_deck), min(7, len(opposing_deck)))
            self.send(player, {"action": "mulligan", "opposing_cards": [card.display_data() for card in seen]})

    def mulligan(self, player, numbers):
        """Put the chosen hand cards back in the deck, shuffle, and draw as many."""
        if not self.in_mulligan or self.mulligan_done[player]:
            return
        hand = self.dict_players_places[player]["Friendly Hand"]
        deck = self.dict_players_places[player]["Friendly Deck"]
        chosen = {n for n in numbers if isinstance(n, int) and 0 <= n < len(hand)}
        to_return = [hand[n] for n in chosen]
        for card in to_return:
            card.move_to(deck)
        deck.shuffle()
        for _ in to_return:
            deck.draw()
        print(f"{player} mulliganed {len(to_return)} card(s)")
        self.mulligan_done[player] = True
        if all(self.mulligan_done.values()):
            self.in_mulligan = False
            self.begin_first_round()

    def begin_first_round(self):
        self.start_new_round()
        self.send("Player 1", {"action": "update_round", "round": self.round, "turn": "1st", "active_player": self.active_player})
        self.send("Player 2", {"action": "update_round", "round": self.round, "turn": "1st", "active_player": self.active_player})
        self.send_thinking("Player 1")
        self.send_thinking("Player 2")
        self.send(self.other_player(self.active_player), {"action": "dont_interact"})
        self.start_turn()

    def start_turn(self):
        """Start of the active player's turn: draw (or lose a goal if the deck is empty), wake up their field, start-of-turn effects."""
        player = self.active_player
        deck = self.dict_players_places[player]["Friendly Deck"]
        own_notice, opponent_notice = "", ""
        if len(deck) > 0:
            deck.draw()
        elif self.score[player] > 0:
            self.remove_goal(player)
            own_notice = "Your deck is empty: you lose a goal! "
            opponent_notice = "Your opponent's deck is empty: they lose a goal! "
        field = self.dict_players_places[player]["Friendly Field"]
        for card in field:
            card.wake_up()
        for card in list(field):
            if card in field:
                card.effect(step.start_turn, card)
        self.send(player, {"action": "interact"})
        self.send(player, {"action": "message", "text": own_notice + self.hint(player)})
        self.send(self.other_player(player), {"action": "message", "text": opponent_notice + "Opponent's turn..."})
        self.refresh_buttons(player)
        self.send_playable(player)

    def can_attack(self, card):
        return not card.tired and (card.position == pos.attack or key.defender_attack in card.all_keywords())

    def refresh_buttons(self, player):
        """Enable the attack/defense buttons only of the field players that can attack right now."""
        for card in self.dict_players_places[player]["Friendly Field"]:
            action = "activate" if self.can_attack(card) else "deactivate"
            self.send(player, {"action": action, "place": "Friendly Field", "number": card.number})

    def other_player(self, player):
        if player == "Player 1":
            return "Player 2"
        else:
            return "Player 1"

    def end_turn_base(self):
        self.force_random = True
        if not self.last_chance:
            for card in self.dict_players_places[self.active_player]["Friendly Field"]:
                if card in self.dict_players_places[self.active_player]["Friendly Field"]:
                    card.effect(step.end_turn, card)
        self.force_random = False
        self.n_cards_played_this_turn = 0
        self.changed_position = False
        self.send(self.active_player, {"action": "deactivate_all"})
        self.send(self.active_player, {"action": "dont_interact"})

    def end_turn_first_player(self):
        self.end_turn_base()
        self.current_turn = "2nd"
        self.active_player = "Player 1" if self.active_player == "Player 2" else "Player 2"
        self.send("Player 1", {"action": "update_round", "round": self.round, "turn": "2nd", "active_player": self.active_player})
        self.send("Player 2", {"action": "update_round", "round": self.round, "turn": "2nd", "active_player": self.active_player})
        self.start_turn()

    def end_turn_second_player(self):
        self.end_turn_base()
        # The coach who played second this round plays first next round
        next_player = self.active_player
        print(f"End of round {self.round}")
        self.perform_last_chance()
        print(f"Start of round {self.round + 1}")
        self.start_new_round()
        if self.game_over:
            return
        self.active_player = next_player
        self.current_turn = "1st"
        self.send("Player 1", {"action": "update_round", "round": self.round, "turn": "1st", "active_player": self.active_player})
        self.send("Player 2", {"action": "update_round", "round": self.round, "turn": "1st", "active_player": self.active_player})
        self.send_thinking("Player 1")
        self.send_thinking("Player 2")
        self.start_turn()

    def base_thinking(self):
        """Thinking given by the current round, without bonuses: it stops growing in extra rounds."""
        return min(self.round, LAST_ROUND)

    def real_cost(self, player, card):
        """Cost of a card for this player, gear reductions included."""
        reduction = 0
        if card.type == typecard.gear:
            field = self.dict_players_places[player]["Friendly Field"]
            reduction = len([c for c in field if key.reduce_gear_cost in c.all_keywords()])
        return max(card.cost - reduction, 0)

    def can_choose_last_chance(self, player, card):
        """Last chance cards are paid with the thinking left, plus some of the next round's."""
        return key.last_chance in card.all_keywords() and self.real_cost(player, card) <= self.thinking[player][0] + int(self.base_thinking() / 2) and card.has_legal_target()

    def choose_last_chance(self, player, still_choosing):
        """Let a player pick (or not) a Last chance card. Runs in one thread per player."""
        self.send(player, {"action": "interact"})
        while True:
            button = "Skip Last chance" if self.last_chance_card[player] is None else "Confirm Last chance"
            chosen = self.last_chance_card[player]
            if chosen is None:
                message = f"Click a Last chance card of your hand to play it before goals are counted, or \"{button}\""
            else:
                borrowed = self.advanced_thinking[player]
                cost = f" (takes {borrowed} thinking from your next round)" if borrowed > 0 else ""
                message = f"{chosen.name} will be played{cost}. Click it again to unselect it, or \"{button}\""
            target_place, target_number = self.ask_for_target(player, ["Friendly Hand"], button=button, message=message,
                                                             valid=lambda card: self.can_choose_last_chance(player, card))
            if target_place == "Infos":
                break
            card = self.get_card(player, target_place, target_number)
            if card is None or not self.can_choose_last_chance(player, card):
                continue
            previous_card = self.last_chance_card[player]
            if previous_card != None:
                # Un-highlight the card chosen before (clicking it again just deselects it)
                self.last_chance_card[player] = None
                self.advanced_thinking[player] = 0
                self.send(player, {"action": "change_position", "place": "Friendly Hand", "number": previous_card.number, "new_position": pos.none})
            if card != previous_card:
                self.last_chance_card[player] = card
                self.advanced_thinking[player] = max(self.real_cost(player, card) - self.thinking[player][0], 0)
                self.send(player, {"action": "change_position", "place": "Friendly Hand", "number": card.number, "new_position": pos.highlighted})
        print(f"Last chance for {player} done")
        self.send(player, {"action": "dont_interact"})
        still_choosing.discard(player)
        if still_choosing:
            self.send(player, {"action": "message", "text": "Waiting for your opponent's Last chance choice..."})

    def perform_last_chance(self):
        first_activating_player = self.other_player(self.active_player)
        second_activating_player = self.active_player
        choosing = [player for player in (first_activating_player, second_activating_player)
                    if any(self.can_choose_last_chance(player, card) for card in self.dict_players_places[player]["Friendly Hand"])]
        if not choosing:
            return
        self.last_chance = True
        # Both coaches choose secretly at the same time; the cards are then revealed in turn order
        self.active_player = "Both"
        for player in ("Player 1", "Player 2"):
            self.send(player, {"action": "update_round", "round": self.round, "turn": "LC", "active_player": self.active_player})
            if player not in choosing:
                self.send(player, {"action": "message", "text": "You have no Last chance card to play: waiting for your opponent's choice..."})
        still_choosing = set(choosing)
        threads = [threading.Thread(target=self.choose_last_chance, args=(player, still_choosing), daemon=True) for player in choosing]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        for player in [first_activating_player, second_activating_player]:
            self.active_player = player
            # forced: the card was already chosen and paid for, so playing it cannot be cancelled
            if self.last_chance_card[player] != None:
                self.send(player, {"action": "interact"})
                if self.last_chance_card[player].type == typecard.player:
                    if self.last_chance_card[player].attack >= self.last_chance_card[player].defense:
                        self.last_chance_card[player].play_effect(pos.attack, forced=True)
                    else:
                        self.last_chance_card[player].play_effect(pos.defense, forced=True)
                else:
                    self.last_chance_card[player].play_effect(pos.none, forced=True)
                self.send(player, {"action": "dont_interact"})
        self.last_chance = False

    def start_new_round(self):
        self.round += 1
        self.thinking["Player 1"] = [self.base_thinking() + self.bonus_thinking["Player 1"] - self.advanced_thinking["Player 1"], self.base_thinking() + self.bonus_thinking["Player 1"]]
        self.thinking["Player 2"] = [self.base_thinking() + self.bonus_thinking["Player 2"] - self.advanced_thinking["Player 2"], self.base_thinking() + self.bonus_thinking["Player 2"]]
        self.last_chance_card = {"Player 1": None, "Player 2": None}
        self.advanced_thinking = {"Player 1": 0, "Player 2": 0}
        self.check_injuries()  # Last Chance cards may have brought players down
        if self.round - 1 > 1:
            total_attack_P1 = sum([card.attack for card in self.P1_Field if card.position == pos.attack])
            total_attack_P2 = sum([card.attack for card in self.P2_Field if card.position == pos.attack])
            total_defense_P1 = sum([card.defense for card in self.P1_Field if card.position == pos.defense])
            total_defense_P2 = sum([card.defense for card in self.P2_Field if card.position == pos.defense])
            if total_attack_P1 > total_defense_P2 and (not ((total_attack_P2 > total_attack_P1) & self.only_highest_attack)):
                self.score_goal("Player 1", from_attack=True)
            if total_attack_P2 > total_defense_P1  and (not ((total_attack_P1 > total_attack_P2) & self.only_highest_attack)):
                self.score_goal("Player 2", from_attack=True)
        if self.round > 1:
            self.end_round_effects()
            self.check_injuries()
            if self.check_game_over():
                return
        can_leave_bench = len([card for card in self.P1_Field if key.no_leaving_bench in card.all_keywords()]) + len([card for card in self.P2_Field if key.no_leaving_bench in card.all_keywords()]) == 0
        for field, bench in ((self.P1_Field, self.P1_Bench), (self.P2_Field, self.P2_Bench)):
            while len(field) < 5 and len(bench) > 0 and can_leave_bench:
                self.return_from_bench(bench[0], field)

    def return_from_bench(self, card, field):
        """A benched player comes back in the position it had when it left, unless it has
        none (e.g. benched by an effect after a reset) or that stat is 0: then its best stat."""
        position = card.position
        stat = card.attack if position == pos.attack else card.defense
        if position not in (pos.attack, pos.defense) or stat <= 0:
            position = pos.attack if card.attack >= card.defense else pos.defense
        card.move_to(field)
        card.change_position(position)
            

    def end_round_effects(self):
        """After scoring: end-of-round card effects, then the round-long modifiers expire."""
        self.force_random = True
        for field in (self.P1_Field, self.P2_Field):
            for card in list(field):
                if card in field:  # an earlier effect may have injured it
                    card.effect(step.end_round, card)
        self.force_random = False
        self.only_highest_attack = False
        self.two_goals = {"Player 1": False, "Player 2": False}

    def check_game_over(self):
        """End the game on a 3-goal lead, or on any lead once round 10 has been played.

        As long as the score is tied after round 10, extra rounds are played.

        Called at the start of a new round, so the round just finished is self.round - 1.
        """
        P1, P2 = self.score["Player 1"], self.score["Player 2"]
        if P1 >= P2 + 3 or P2 >= P1 + 3 or (self.round > LAST_ROUND and P1 != P2):
            winner = "Player 1" if P1 > P2 else "Player 2"
            self.finish_game(winner, self.round - 1)
            return True
        return False

    def finish_game(self, winner, final_round, gave_up=False):
        """Save the result and show both players their end screen. gave_up: the loser conceded."""
        P1, P2 = self.score["Player 1"], self.score["Player 2"]
        print(f"Game over in round {final_round}: {P1}-{P2}, winner: {winner}{' (opponent gave up)' if gave_up else ''}")
        self.game_over = True
        self.save_game_result(winner, final_round)
        for player in ("Player 1", "Player 2"):
            self.send(player, {"action": "dont_interact"})
            self.send(player, {"action": "game_over", "winner": winner, "P1_score": P1, "P2_score": P2, "round": final_round, "gave_up": gave_up})

    def save_game_result(self, winner, final_round):
        """Add this game to game_results.json, which summary_results.py turns into tables."""
        result = {
            "deck_P1": self.deck_names["Player 1"],
            "deck_P2": self.deck_names["Player 2"],
            "score_P1": self.score["Player 1"],
            "score_P2": self.score["Player 2"],
            "final_turn": final_round,
            "winner": {"Player 1": "P1", "Player 2": "P2"}[winner],
        }
        try:
            try:
                with open(RESULTS_FILE, "r") as file:
                    results = json.load(file)
            except FileNotFoundError:
                results = []
            results.append(result)
            with open(RESULTS_FILE, "w") as file:
                json.dump(results, file)
        except (OSError, ValueError) as e:
            print(f"Could not save the game result: {e}")  # the players still get their end screen

    def score_goal(self, player, from_attack=False):
        """from_attack: the end-of-round goal from attack beating defense, the only kind
        that counts double in round 10 and in extra rounds (goals from card effects, like Dracola's, don't)."""
        other_player = "Player 1" if player == "Player 2" else "Player 2"
        player_field = self.dict_players_places[player]["Friendly Field"]
        other_field = self.dict_players_places[player]["Opposing Field"]
        no_goals = len([card for card in other_field if key.no_opposing_goals in card.all_keywords()]) > 0
        last_round_attack = from_attack and self.round - 1 >= LAST_ROUND  # scored at the start of the next round
        two_goals = self.two_goals[player] or last_round_attack
        score_increase = 1 if not two_goals else 2
        if not no_goals:
            print(f"Goal ({score_increase}) for {player}")
            self.score[player] += score_increase
            self.send(player, {"action": "update_score", "P1_score": self.score["Player 1"], "P2_score": self.score["Player 2"]})
            self.send(other_player, {"action": "update_score", "P1_score": self.score["Player 1"], "P2_score": self.score["Player 2"]})
            goals = "a goal" if score_increase == 1 else f"{score_increase} goals"
            self.tell_both(player, f"You scored {goals}!", f"Opponent scored {goals}!")
            for card in player_field:
                card.effect(step.goal_scored, card)
                
    def remove_goal(self, player):
        other_player = "Player 1" if player == "Player 2" else "Player 2"
        if self.score[player] > 0:
            print(f"Goal removed for {player}")
            self.score[player] -= 1
            self.tell_both(player, "You lost a goal", "Opponent lost a goal")
        self.send(player, {"action": "update_score", "P1_score": self.score["Player 1"], "P2_score": self.score["Player 2"]})
        self.send(other_player, {"action": "update_score", "P1_score": self.score["Player 1"], "P2_score": self.score["Player 2"]})

    def send_flight(self, card, start, end):
        """Show both players a card going from a place to another. To send before it really moves.
        start: the card it leaves from (None: the card comes from nowhere, nothing is shown).
        end: a place, LAST_TACTIC, or the card that receives it."""
        if self.round == 0 or start is None or start.place is None or start.place == end:
            return  # round 0: starting hands and mulligan
        for player in ("Player 1", "Player 2"):
            origin = {"place": self.place_mapping[start.place][player]}
            if start.place in self.list_graphic_places and origin["place"] != "Opposing Hand":
                origin["number"] = start.number
            if end == LAST_TACTIC:
                target = {"place": f"{'Friendly' if card.owner == player else 'Opposing'} {LAST_TACTIC}"}
            elif isinstance(end, Place):
                target = {"place": self.place_mapping[end][player]}
            else:
                target = {"place": self.place_mapping[end.place][player], "number": end.number}
            message = {"action": "fly", "from": origin, "to": target, "leaves": start is card}
            # A card going from a hidden place to another stays secret, like when the opponent draws
            if not {origin["place"], target["place"]} <= {"Opposing Hand", "Opposing Deck"}:
                message["card"] = card.flying_data()
            self.send(player, message)

    def add_card_gameboard(self, card, place):
        dict_places = self.get_gameboard_places_from_game_places(place)
        for player in dict_places.keys():
            if not dict_places[player] == "Opposing Hand":
                data = card.display_data()
                if dict_places[player] == "Friendly Hand":
                    data["cost"] = card.shown_cost = self.real_cost(player, card)
                self.send(player, {"action": "create", "card": data, "place": dict_places[player]})

    def remove_card_gameboard(self, card):
        dict_places = self.get_gameboard_places_from_game_places(card.place)
        for player in dict_places.keys():
            if not dict_places[player] == "Opposing Hand":
                self.send(player, {"action": "remove", "place": dict_places[player], "number": card.number})

    def get_gameboard_places_from_game_places(self, place):
        return self.place_mapping.get(place, {})

    def activate_buttons(self, card):
        dict_places = self.get_gameboard_places_from_game_places(card.place)
        self.send(self.active_player, {"action": "activate", "place": dict_places[self.active_player], "number": card.number})
        
    def deactivate_buttons(self, card):
        dict_places = self.get_gameboard_places_from_game_places(card.place)
        self.send(self.active_player, {"action": "deactivate", "place": dict_places[self.active_player], "number": card.number})

    def injure(self, card):
        target_hospital = self.dict_players_places[card.owner]["Friendly Hospital"]
        card.move_to(target_hospital)

    def injure_all(self, array_cards):
        for card in array_cards:
            card.stats_when_injured = (card.get_position_stat(), card.get_non_position_stat())
            card.reset()
            self.injure(card)

    def injure_step(self, array_cards):
        array_cards = list(array_cards)  # a copy: callers may pass a field, which empties as cards are injured
        self.send_cards_event("injured", array_cards)
        self.injure_all(array_cards)
        for card in array_cards:
            card.effect(step.injury, card)
            card.remove_gear(change_stats=False)
            card.keywords = card.init_keywords
        other_player = "Player 1" if self.active_player == "Player 2" else "Player 2"
        for player in [other_player, self.active_player]:
            for card in self.dict_players_places[player]["Friendly Field"]:
                for n in range(len([card for card in array_cards if card.owner == player])):
                    card.effect(step.injured_friend, card)
                for n in range(len([card for card in array_cards if card.owner != player])):
                    card.effect(step.injured_opponent, card)

    def summon(self, player, card, position=pos.none):
        self.add_card_in_holder(card, player)
        self.summoning = True
        try:
            card.play_effect(position, forced=True)
        finally:
            self.summoning = False
        return card

    def ask_for_target(self, player, places, have_to_select=False, message=None, valid=None, button="Cancel", card=None):
        """card: the one that needs a target, message: what the target is for.
        button: text of the button that answers without choosing a card (unless have_to_select).
        valid(card) tells which cards of the places can be chosen (default: all).
        Returns (place, number) of one of those cards, or ("Infos", -999) if none was chosen."""
        legal = {place: [card.number for card in self.dict_players_places[player][place] if valid is None or valid(card)] for place in places}
        if have_to_select and not any(legal.values()):
            return "Infos", -999  # nothing to choose: don't wait for an answer that can't come
        if message is None:
            message = "Choose a card in: " + ", ".join(place.lower() for place in places)
        if not have_to_select and f'"{button}"' not in message:
            message += f' (or click "{button}")'
        # What can still be cancelled stays secret, e.g. a card in hand that needs room on the field
        public = card is not None and (have_to_select or card.place is None)
        if player == self.active_player or self.active_player == "Both":
            print(f"Ask for target for {player}")
            tag = next(self.tags) % len(self.targets)
            self.waiting_for_target = True
            self.send_piles()
            self.send(player, {"action": "ask_for_target", "tag": tag, "place": places, "targets": legal, "have_to_select": have_to_select, "message": message, "button": button,
                               "source": self.source_data(player, card), "context": self.queue_context()})
            if public:
                self.show_choosing(player, card)
            print(f"Waiting for target from {player}")
            with self.answer_arrived:
                self.answer_arrived.wait_for(lambda: self.targets[tag][0] != "" or self.targets[tag][1] != 0)
            target_place, target_number = self.targets[tag]
            print(f"Target for {player}: {target_place} {target_number}")
            self.targets[tag] = ["", 0]
            self.waiting_for_target = False
            if public:
                self.show_choice_made(player)
            if target_number not in legal.get(target_place, []):
                if have_to_select or target_place != "Infos":
                    # The client only lets legal targets be clicked, but its answer is never trusted
                    print(f"Illegal target from {player}, asking again")
                    return self.ask_for_target(player, places, have_to_select, message, valid, button, card)
                target_number = -999
        else:
            real_places = [place for place in places if legal[place]]
            if len(real_places) == 0:
                target_place = "Infos"
                target_number = -999
            else:
                place_number = random.randint(0, len(real_places) - 1)
                target_place = real_places[place_number]
                target_number = random.choice(legal[target_place])
        if public and target_place in ("Friendly Field", "Opposing Field"):
            target = self.dict_players_places[player][target_place][target_number]
            self.tell_both(player, f"{card.name} targeted {target.name}", f"{card.name} targeted {target.name}")
        return target_place, target_number

    def wait_for_card_choice(self, for_card_name):
        """Number of the card picked in the window opened by Place.ask_card."""
        choices = self.dict_card_choices
        with self.answer_arrived:
            self.answer_arrived.wait_for(lambda: choices[for_card_name] != [])
            number = choices[for_card_name][0]
            choices[for_card_name] = []
        return number

    def fill_deck(self, player, deck_name, cards):
        """cards: [identity, name] of each card, already checked with deck_problem."""
        self.deck_names[player] = deck_name
        deck_list = [dict_all[card_name]() for (_, card_name) in cards]
        for card in deck_list:
            card.owner = player
            card.add_to_game(self)
            card.add_to_place(self.dict_players_places[player]["Friendly Deck"])
        self.dict_players_places[player]["Friendly Deck"].shuffle()

    def get_card(self, player, place_name, number):
        """The card a client refers to, or None if the reference is out of date.

        Clients can send a click about a card that has moved in the meantime, especially
        over a slow connection, so client indices are never trusted blindly.
        """
        place = self.dict_players_places[player].get(place_name)
        if place is None or not isinstance(number, int) or not 0 <= number < len(place):
            print(f"Ignoring out-of-date reference from {player}: {place_name} #{number}")
            return None
        return place[number]

    def act_on(self, instruction, player):
        self.apply_instruction(instruction, player)
        if instruction["action"] not in ANSWERS:
            self.send_piles()  # an answer only wakes up the thread of the action that waits for it

    def apply_instruction(self, instruction, player):
        action = instruction["action"]
        if action == "target":
            with self.answer_arrived:
                self.targets[instruction["tag"]] = [instruction["place"], instruction["number"]]
                self.answer_arrived.notify_all()
        if action == "chose_card_to_play":
            card = self.get_card(player, instruction["place"], instruction["number"])
            if card != None and self.dict_card_choices[instruction["select_for"]] == [] and not card.name == instruction["select_for"]:
                with self.answer_arrived:
                    self.dict_card_choices[instruction["select_for"]] = [card.number]
                    self.answer_arrived.notify_all()
        if action == "mulligan" and self.started:
            self.mulligan(player, instruction.get("numbers", []))

        turn_actions = ("main_action", "position_chosen", "info_button", "give_up", "attack", "defense", "position_decision")
        if action in turn_actions and (not self.started or self.game_over or self.in_mulligan or player != self.active_player or self.last_chance):
            print(f"Ignoring {action} from {player}: not their turn")
            return
        if action in turn_actions:
            self.notice_sent = False
            self.turn_action(action, instruction, player)
            # Whatever the action did, a field player left with 0 in its position stat is injured
            if not self.game_over:
                self.check_injuries()
                if action != "info_button" and not self.notice_sent:  # start_turn has its own message
                    self.send(player, {"action": "message", "text": self.hint(player)})
                if action != "info_button":  # start_turn already did it
                    self.send_playable(player)

    def check_injuries(self):
        """Injure every field player whose position stat is 0. Injury effects can lower other
        players' stats, so repeat until nobody else is down."""
        for _ in range(20):  # safety net against effects that loop forever
            to_injure = [card for field in (self.P1_Field, self.P2_Field) for card in field
                         if card.position in (pos.attack, pos.defense) and card.should_die()]
            if not to_injure:
                return
            self.injure_step(to_injure)

    def turn_action(self, action, instruction, player):
        if action == "main_action":
            card = self.get_card(player, instruction["place"], instruction["number"])
            if card == None:
                return
            if instruction["place"] == "Friendly Hand" and self.pending_position[player] == None:
                if self.thinking[player][0] >= self.real_cost(player, card):
                    if not card.has_legal_target():
                        self.notify(player, f"{card.name} has no legal target: it can't be played now", card)
                    elif card.type == typecard.player:
                        # Remember the card: the answer only says which position was chosen
                        self.pending_position[player] = card
                        self.activate_buttons(card)
                        self.notify(player, f"Choose the position of {card.name}: click its attack or its defense (or click \"Cancel\")", card)
                        self.send(player, {"action": "ask_for_position", "place": card.place.name, "number": card.number})
                    else:
                        card.play_effect(pos.none)
            if instruction["place"] == "Friendly Field":
                if card.has_attacked:
                    self.notify(player, f"{card.name} already attacked this turn: it can't change position", card)
                elif card.tired == False and self.changed_position:
                    self.notify(player, "You can only change the position of one player per turn")
                elif card.tired == False and card.get_non_position_stat() <= 0:
                    self.notify(player, f"{card.name} has 0 in its other position: it can't change position", card)
                elif card.tired == False:
                    self.send(player, {"action": "position_decision", "place": instruction["place"], "number": card.number})
        if action == "position_chosen":
            card = self.pending_position[player]
            self.pending_position[player] = None
            if card == None or card.place != self.dict_players_places[player]["Friendly Hand"]:
                return
            chosen_stat = card.attack if instruction["position"] == pos.attack else card.defense
            if instruction["position"] == pos.none or chosen_stat <= 0:
                # Cancelled, or a position where it would be injured right away
                self.deactivate_buttons(card)
            else:
                card.play_effect(instruction["position"])
        if action == "info_button":
            pending = self.pending_position[player]
            if pending != None:
                self.pending_position[player] = None
                if pending.place == self.dict_players_places[player]["Friendly Hand"]:
                    self.deactivate_buttons(pending)
            if self.current_turn == "1st":
                self.end_turn_first_player()
            else:
                self.end_turn_second_player()
        if action == "give_up":
            # The score is kept as it is: only the winner is decided by giving up
            self.finish_game(self.other_player(player), self.round, gave_up=True)
        if action in ("attack", "defense"):
            attacker = self.get_card(player, "Friendly Field", instruction["number"])
            if attacker == None:
                return
            allowed = action == "attack" or key.defender_attack in attacker.all_keywords()
            if allowed and attacker.tired == False and len(self.dict_players_places[player]["Opposing Field"]) > 0:
                # Defenders must be attacked first, except those that can't be targeted: they protect nobody
                blocked = any(card.position == pos.defense and key.untargetable_combat not in card.all_keywords()
                              for card in self.dict_players_places[player]["Opposing Field"])

                def can_be_attacked(card):
                    return (card.position == pos.defense or not blocked or key.flying in attacker.all_keywords()) and key.untargetable_combat not in card.all_keywords()
                target_place, target_number = self.ask_for_target(player, ["Opposing Field"], message=f"Choose the opposing player that {attacker.name} attacks", valid=can_be_attacked, card=attacker)
                defender = self.get_card(player, target_place, target_number) if target_place == "Opposing Field" else None
                if defender == None or attacker.place != self.dict_players_places[player]["Friendly Field"]:
                    return  # cancelled, or something moved while choosing
                self.tell_both(player, f"Your {attacker.name} attacked {defender.name}", f"Opposing {attacker.name} attacked {defender.name}")
                attacker.combat(defender)
                if attacker.place == self.dict_players_places[player]["Friendly Field"]:
                    self.deactivate_buttons(attacker)
        if action == "position_decision":
            card = self.get_card(player, instruction["place"], instruction["number"])
            if card == None or instruction["place"] != "Friendly Field":
                return
            stuck = key.stuck_attack in card.all_keywords() or key.stuck_defense in card.all_keywords()
            if not stuck and not card.tired and not self.changed_position and card.get_non_position_stat() > 0:
                self.changed_position = True
                card.tired = True
                if card.position == pos.attack:
                    card.change_position(pos.defense)
                else:
                    card.change_position(pos.attack)
                self.deactivate_buttons(card)
