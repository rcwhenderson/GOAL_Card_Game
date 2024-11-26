import json
from collections import defaultdict
from tabulate import tabulate

# Sample JSON data
with open('/home/henderson/Documents/GOAL_Card_Game/game_results.json', 'r') as file:
    data = json.load(file)

# Initialize dictionaries for summary statistics and matchup results
deck_stats = defaultdict(lambda: {"games": 0, "wins": 0, "total_score": 0, "total_turns": 0, "total_opposing_score": 0})
matchup_results = defaultdict(lambda: defaultdict(lambda: {"wins": 0, "losses": 0}))

# Process each game result
for game in data:
    deck_P1, deck_P2 = game["deck_P1"], game["deck_P2"]
    score_P1, score_P2 = game["score_P1"], game["score_P2"]
    final_turn = game["final_turn"]
    winner = game["winner"]

    # Update game count and score/turn stats for each deck
    deck_stats[deck_P1]["games"] += 1
    deck_stats[deck_P2]["games"] += 1
    deck_stats[deck_P1]["total_score"] += score_P1
    deck_stats[deck_P2]["total_score"] += score_P2
    deck_stats[deck_P1]["total_turns"] += final_turn
    deck_stats[deck_P2]["total_turns"] += final_turn
    deck_stats[deck_P1]["total_opposing_score"] += score_P2
    deck_stats[deck_P2]["total_opposing_score"] += score_P1

    # Update win stats based on the winner
    if winner == "P1":
        deck_stats[deck_P1]["wins"] += 1
        matchup_results[deck_P1][deck_P2]["wins"] += 1
        matchup_results[deck_P2][deck_P1]["losses"] += 1
    elif winner == "P2":
        deck_stats[deck_P2]["wins"] += 1
        matchup_results[deck_P2][deck_P1]["wins"] += 1
        matchup_results[deck_P1][deck_P2]["losses"] += 1

# Prepare data for the summary table
summary_table_data = []
for deck, stats in deck_stats.items():
    avg_score = stats["total_score"] / stats["games"] if stats["games"] > 0 else 0
    avg_turns = stats["total_turns"] / stats["games"] if stats["games"] > 0 else 0
    avg_opposing_score = stats["total_opposing_score"] / stats["games"] if stats["games"] > 0 else 0
    win_rate = (stats["wins"] / stats["games"]) * 100 if stats["games"] > 0 else 0
    summary_table_data.append([deck, stats["games"], stats["wins"], f"{win_rate:.1f}%", f"{avg_score:.2f}", f"{avg_opposing_score:.2f}", f"{avg_turns:.2f}"])

# Set headers and print the summary table
summary_headers = ["Deck", "Games Played", "Wins", "Win Rate", "Avg Score", "Avg Opposing Score", "Avg Turns"]
# print("Summary Table:")
# print(tabulate(summary_table_data, headers=summary_headers, tablefmt="grid"))

# Prepare data for the double-entry matchup table
all_decks = sorted(deck_stats.keys())
matchup_table_data = []
for deck_P1 in all_decks:
    row = [deck_P1]
    for deck_P2 in all_decks:
        if (deck_P1 == deck_P2):
            row.append("—")  # No self-matchup
        else:
            result = matchup_results[deck_P1][deck_P2]
            row.append(f"{result['wins']}-{result['losses']}")
    matchup_table_data.append(row)

# Set headers and print the double-entry matchup table
matchup_headers = ["Deck"] + all_decks
# print("\nMatchup Table:")
# print(tabulate(matchup_table_data, headers=matchup_headers, tablefmt="grid"))

# Save the summary table to a file
with open('/home/henderson/Documents/GOAL_Card_Game/summary_table.txt', 'w') as file:
    file.write("Summary Table:\n")
    file.write(tabulate(summary_table_data, headers=summary_headers, tablefmt="grid"))

# Save the matchup table to a file
with open('/home/henderson/Documents/GOAL_Card_Game/matchup_table.txt', 'w') as file:
    file.write("Matchup Table:\n")
    file.write(tabulate(matchup_table_data, headers=matchup_headers, tablefmt="grid"))