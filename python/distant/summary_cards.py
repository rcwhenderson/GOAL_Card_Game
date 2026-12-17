from define_cards import dict_wildlife, dict_historical, dict_fantasy, dict_futuristic, dict_monstrous

# Cards that only exist by being summoned: they can't be put in a deck, so they are not counted
SUMMONED_ONLY = {"Ant", "Hyena", "Hound", "Locust", "Mother Orca", "Snake", "Musketeer", "Huge Knight",
                 "Wooden Chest", "Robot", "Alien", "Other Side", "Goblin"}

def summarize_cards(all_dicts):
    summary = {}
    for card_ID, card_dict in all_dicts.items():
        if card_ID not in summary:
            summary[card_ID] = {
                'total': 0,
                'rarity': {"SUBSTITUTE" : 0, "STARTER" : 0, "STAR" : 0},
                'type' : {"PLAYER": 0, "TACTIC": 0, "GEAR": 0},
                }
            for card_name, card_func in card_dict.items():
                if card_name in SUMMONED_ONLY:
                    continue
                card = card_func()
                summary[card_ID]['total'] += 1
                rarity = card.rare
                summary[card_ID]['rarity'][rarity] = summary[card_ID]['rarity'].get(rarity, 0) + 1
                summary[card_ID]['type'][card.type] = summary[card_ID]['type'].get(card.type, 0) + 1
    return summary

all_dicts = {
    'wildlife': dict_wildlife,
    'historical': dict_historical,
    'fantasy': dict_fantasy,
    'futuristic': dict_futuristic,
    'monstrous': dict_monstrous
}

summary = summarize_cards(all_dicts)

def print_summary(summary):
    for card_ID, details in summary.items():
        print(f"Card ID: {card_ID}")
        print(f"  Total: {details['total']}")
        print("  Rarity:")
        for rarity, count in details['rarity'].items():
            print(f"    {rarity}: {count}")
        print("  Type:")
        for type_name, count in details['type'].items():
            print(f"    {type_name}: {count}")
        print("\n")

print_summary(summary)
