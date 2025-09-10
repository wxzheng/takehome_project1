"""
Simulation.py

Purpose:
    - Simulate multiple concurrent games across multiple players
    - Assert correctness of game outcomes
    - Output top 3 players by win ratio after N games
"""

import threading, random, time
from GameCache import get_leaderboard
import random
import time
from Player import Player
from GameSession import GameSession
from Grid import Grid
from constants import *

# --- Helper Functions ---
def create_session() -> int:
    new_session = GameSession.Create() #auto increase session id
    return new_session.get_id()

def create_players(totalcount):
    #assume ids start from 1
    players = []
    for id in range(1, totalcount + 1):
        player = Player.GetOrCreateFail(id)
        players.append(player)
    
    return players

#join a game session
def join_session(session_id, player):
    try:
        cur_session = GameSession.GetOrCreateFail(session_id)
        
        def join_callback():
            if not cur_session.join_game(player):
                raise Exception(f"game cannot be join for {player}")
            
            #auto start game if can start
            if cur_session.has_enough_player() and not cur_session.start_game():
                raise Exception(f"game cannot be started for {player}")

        GameSession.transact(join_callback)
    except Exception as e:
        print("Error: failed to join sessions!")

def make_move(session_id, player_id, cell):
    row, col = cell

def get_random_cell(cur_session):
    if not cur_session:
        raise Exception("cannot find cell")
    
    grid = cur_session.grid
    empty_cells = [(r, c) 
                   for r in range(len(grid)) 
                   for c in range(len(grid[0])) 
                   if grid[r][c] == EMPTY_CELL]
    
    return random.choice(empty_cells) if empty_cells else None
            
# --- Game Simulation Logic ---
def play_game(player1, player2):
    """
    Simulate one full game between two players.
    """
    #join games, and game starts if enough players
    session_id = create_session()
    join_session(session_id, player1)
    join_session(session_id, player2)
    
    cur_session = GameSession.GetOrFail(session_id)
    
    def end_game_callback():
        cur_session.end_game()
    
    time_out = 100
    cnt = 0
    while cur_session.is_in_progress():
        #pick empty random move for each player at their turn
        random_r, random_c = get_random_cell(cur_session)
        player_id = cur_session.get_current_player_id()
        cur_session.move(player_id, random_r, random_c)
        
        if cur_session.is_finished():
            GameSession.transact(end_game_callback)
        
        cnt += 1
        if cnt >= time_out:
            #something wrong with simulation, force to end
            raise Exception("Error: cannot finish game {cur_session}"!)

        # Small sleep to simulate human delay
        time.sleep(0.01)

# --- Concurrent Simulation ---
def run_simulation(num_games=10, nums_players=4):
    """
    Run multiple games concurrently.
    """
    threads = []
    players = create_players(nums_players)
    
    for _ in range(num_games):
        player_pair = random.sample(players, 2)
        t = threading.Thread(target=play_game, args=tuple(player_pair))
        t.start()
        threads.append(t)
        time.sleep(0.01)

    for t in threads:
        t.join()

    # After all games, get top players and scores for these games
    print("Simulation finished. Display leaderboard here.")
    print(get_leaderboard(PLAYER_LEADER_BOARD_EFFICIENCY)) #return an array of player id : efficiency score

# --- Main Execution ---
if __name__ == "__main__":
    run_simulation()
