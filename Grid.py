    """
    class for defining the game grid
    need to improve when grid is bigger, like cache each rows, cols, diagonals with player count
    instead of checking the whole grid every time
    """
    
class Grid(DBModel):
    __tablename__ = "grids"

    grid_id = Column(Integer, primary_key=True, autoincrement=True)
    rows = Column(Integer, nullable=False)
    cols = Column(Integer, nullable=False)
    grid = Column(JSON, nullable=False)  # store 2D list as JSON, update if grid is big
    
    def __init__(self, grid_id, rows, cols):
        self.id = grid_id
        self.rows = rows
        self.cols = cols
        self.grid = [[0 for _ in range(cols)] for _ in range(rows)]
    
    #return invalid if player cannot make the move, return winner or draw if there's result after the move 
    def move(self, player_id, row, col) -> bool:
        if row < 0 or row >= self.rows or col < 0 or col >= self.cols:
            return False
        
        if self.grid[row][col] != EMPTY_CELL:
            return False
        
        if self.is_finished():
            return False
    
        #make a move
        self.grid[row][col] = player_id
        return True
    
    def is_finished(self):
        return self.is_draw() or self.has_winner()

    def get_winner(self):
        # check rows
        for row in self.grid:
            if row[0] != EMPTY_CELL and all(cell == row[0] for cell in row):
                return row[0]

        # check columns
        for col in range(self.cols):
            if self.grid[0][col] != EMPTY_CELL and all(self.grid[row][col] == self.grid[0][col] for row in range(self.rows)):
                return self.grid[0][col]

        # check main diagonal
        if self.grid[0][0] != 0 and all(self.grid[i][i] == self.grid[0][0] for i in range(self.rows)):
            return self.grid[0][0]

        # check anti-diagonal
        if self.grid[0][self.rows - 1] != 0 and all(self.grid[i][self.rows - i - 1] == self.grid[0][self.rows - 1] for i in range(self.rows)):
            return self.grid[0][self.rows - 1]

        return None  # no winner
    
    def is_winner(self, player_id):
        #check rows
        for row in self.grid:
            if all(cell == player_id for cell in row):
                return True
        
        #check columns
        for col in range(self.cols):
            if all(self.grid[row][col] == player_id for row in range(self.rows)):
                return True
            
        # check main diagonal
        if all(self.grid[i][i] == player_id for i in range(self.rows)):
            return True
        
        # check anti-diagonal
        if all(self.grid[i][self.rows - i - 1] == player_id for i in range(self.rows)):
            return True
        
        return False
        
    def clear(self):
        self.grid = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        
    def is_draw(self):
        return all(cell != 0 for row in self.grid for cell in row)
    
    def get_total_moves_per_player(self, player_id): #keep a counter and update whenver player place a move if grid is too big
        if not player_id:
            return 0
        
        return sum(cell == player_id for row in grid for cell in row)