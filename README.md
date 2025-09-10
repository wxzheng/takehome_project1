# Game Backend Overview

## Classes

### `Grid` class
- Saves the actual **3×3 grid progress** while players are playing.

### `GameSession` class
- Main logic for **player join**, **game start**, and **game end**.

### `GameSessionPlayer` class
- Stores **player information for a specific game**.

### `Player` class
- Stores **general player information**.  
- One player can join multiple games and maps to multiple `GameSessionPlayer` records.

### `constants`
- Defines **all constants** used in the code.  
- Can be upgraded to **class-specific constants** for better readability.

### `DBModel` class
- **Abstract base class** for all the above classes.  
- Handles **DB operations** and ensures each model maps to a DB table.

### `GameCache` class
- Handles **Redis-related operations**.  
- Saves DB objects to cache, manages **custom game stats**, and **generates leaderboards**.

## other requirements:

### Leaderboard
- Currently uses **efficiency** calculated from `GameSessionPlayer` stats in Redis.  
- Can be extended to generate **win-count only leaderboard**.

## Tests
- `tests` directory contains **unit test skeletons** for each model.  

---

## Things To Do

1. Test **simulation script** when SQLite connection is setup.  
2. Test **Redis connection**.  
3. Complete **unit tests** for each model.  
4. Complete logic for **saving data to Redis cache** and batch-saving to DB for better performance.  
5. Make `Grid` more **efficient for larger grid sizes**; currently checks the whole grid for actions.
6. Create client side and can call to the server side to play the game