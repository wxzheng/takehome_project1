#session for the game, currently only for 2 players per each session
from constants import *
import warnings
from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship

class GameSession(DBModel):
    __tablename__ = "game_session"

    session_id = Column(Integer, autoincrement=True, primary_key=True)
    grid_id = Column(Integer, ForeignKey("grids.grid_id"))
    cur_player_ind = Column(Integer, default=-1)
    game_state = Column(Integer, default=NEW_GAME)
    winner = Column(Integer, default=NONE_WINNER)

    grid = relationship("Grid")
    
    #when create, will create a grid
    def __init__(self, session_id, grid_size=(GRID_ROWS, GRID_COLS)):
        row_size, col_size = grid_size
        Grid.Create(row_size, col_size)
        
        self.players = [] #array of player ids, need to in sync with saved GameSessionPlayer
        
        #DB fields
        self.grid_id = self.grid.get_id() #foreign key
        self.session_id = session_id #primary key
        self.cur_player_ind = -1 #index for self.players
        self.game_state = NEW_GAME
        self.winner = NONE_WINNER #player id who won
        
    def get_id(self) -> int:
        return self.session_id
    
    def get_state(self) -> int:
        return self.game_state
    
    def get_grid(self) -> Grid:
        return Grid.GetOrFail(self.session_id, self.grid_id)
    
    def get_session_player(self, player_id) -> GameSessionPlayer:
        return GameSessionPlayer.GetOrFail(self.session_id, player_id)
    
    def is_new_game(self) -> bool:
        return self.get_state() == NEW_GAME
    
    def is_in_progress(self) -> bool:
        return self.get_state() == IN_PROGRESS
    
    #function needs to be saved
    def set_state(self, state):
        self.game_state = state
        
    def has_enough_player(self):
        return len(self.players) == PLAYERS_PER_SESSION

    #function needs to be saved
    #save player ids if valid and create GameSessionPlayer for each joined player
    def join_game(self, player) -> bool:
        if self.has_enough_player(): #enough player, cannot allow join
            return False
        
        if not player:
            warnings.warn(f"Player doesn't exist")
            return False
        
        if not self.is_new_game():
            warnings.warn(f"P game session{self.id} cannot be joined, not a new game")
            return False
        
        player_id = player.get_id()
        if player_id in self.players:
            warnings.warn(f"Player {player_id} already in the game")
            return False
        
        self.add_player(player_id)            
        return True
    
    def add_player(self, player_id):
        GameSessionPlayer.Create(player_id)
        self.players.append(player_id)

    #function needs to be saved
    #save player ids if valid and set game status to in progress
    def start_game(self, start_player_ind = DEFAULT_START_PLAYER) -> bool:
        if len(self.players) != PLAYERS_PER_SESSION:
            return False
        
        self.set_state(IN_PROGRESS)
        self.cur_player_ind = start_player_ind
        return True
    
    def end_game(self):
        self.set_state(FINISHED)
        grid = self.get_grid()
        player_id = grid.get_winner()
        if not player_id:
            return

        self.winner = player_id
        move_count = grid.get_total_moves_per_player(player_id)
        GameSessionPlayer.UpdateGameResult(self.session_id, player_id, move_count)
        
        #udpate session player
        session_player = self.get_session_player(player_id)
        session_player.update_result(True, move_count)
        
    def can_player_move(self, player_id) -> bool:
        if not player_id:
            return False
        
        if self.players[self.cur_player_ind] != player_id:
            return False
        
        return True
    
    def next_player_ind(self) -> int:
        next_ind = (self.cur_player_ind + 1) % PLAYERS_PER_SESSION
        return next_ind

    def get_current_player_id(self) -> int:
        return self.players[self.cur_player_ind]
    
    def move(self, player_id, row, col):
        self.grid.move(player_id, row, col)
        self.post_move(player_id)
    
    def post_move(self, player_id):
        self.cur_player_ind = self.next_player_ind()
        
    def is_finished(self):
        return self.grid.is_finished()