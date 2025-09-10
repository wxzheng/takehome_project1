#class for defining the player, right now only for the player id, can expand later
class Player(DBModel):
    __tablename__ = "player"

    # Primary key
    player_id = Column(Integer, primary_key=True, autoincrement=True)
    
    def __init__(self, player_id):
        self.player_id = player_id

    def get_id(self):
        return self.player_id
    

    