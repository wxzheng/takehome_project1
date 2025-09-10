#model for players attending a game, in case there will be more than 2 players
#Track player per game progress
from GameCache import cache
import json
from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship

class GameSessionPlayer(DBModel):
    __tablename__ = "game_session_player"
    
    session_id = Column(Integer, primary_key=True)
    player_id = Column(Integer, primary_key=True)
    
    moves_count = Column(Integer, default=0, nullable=False)
    win = Column(Boolean, default=False, nullable=False)
    
    def __init__(self, session_id, player_id):
        self.session_id = session_id
        self.player_id = player_id
        self.moves_count = 0
        self.win = False
    
    def update_result(has_won, total_count):
        self.win = has_won
        self.moves_count = total_count
        
        #cache accumulated wins and counts
        key = self.get_cache_key()
        data = cache.get(key)
        win_count = 1 if self.win else 0
        move_count = self.moves_count
        
        if data:
            stats = json.loads(data)
            win_count += stats['total_win']
            move_count += stats['total_moves']
        
        #save stats to cache, for leaderboard calculation 
        stats = {"total_win" : win_count, "total_moves": move_count}
        with cache.lock(key):
            cache.set_object(key, stats)
        
        #add to leaderboard
        if win_count > 0:
            effiency = move_count/win_count
            cache.save_to_leaderboard(PLAYER_LEADER_BOARD_EFFICIENCY, {self.player_id: effiency})
            
    def get_cache_key(self):
        return f"GameSessionPlayer.{self.player_id}"