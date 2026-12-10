"""Fruit fly connectome agent — drop-in for snake game.

USAGE IN YOUR CODE:
    from fly_connectome_agent import FruitFlyAgent
    
    agent = FruitFlyAgent(grid_size="small")
    
    # In your game loop:
    direction = agent.get_direction(snake, apple)
    snake = moveSnake(snake, direction)
    if hasEaten(snake, apple):
        agent.update(ate_apple=True)
        apple = makeApple(snake)  # your function
    else:
        agent.update(ate_apple=False)
    
    if collisionCheck(snake):
        agent.on_death()
        # reset game...
"""
import sys
import random

sys.path.insert(0, '/Users/joshua/Downloads/Snake-bot--main/fly-connectome-learning')
from flylearn import ConnectomeSnakeAdapter

GRID_SIZE_MAP = {
    "small": (10, 10),
    "medium": (20, 20),
    "large": (30, 30),
    "extra large": (40, 40),
}


class FruitFlyAgent:
    """Snake agent using real fruit fly connectome + Q-learning."""

    def __init__(self, grid_size="large", seed=1, alpha=0.1, gamma=0.9):
        self.adapter = ConnectomeSnakeAdapter(
            gridsizes=GRID_SIZE_MAP,
            seed=seed,
        )
        self.grid_size = grid_size
        self.alpha = alpha
        self.gamma = gamma
        self.q_table = {}
        self.last_state = None
        self.step_count = 0
        self.total_score = 0

    def get_direction(self, snake, apple):
        """Choose direction using connectome + Q-learning."""
        if not snake or not apple:
            return (0, 1)

        # Safety: regenerate apple if it's on the snake
        if apple in snake:
            apple = self._safe_make_apple(snake)

        self.last_state = (list(snake), apple)
        state_key = (tuple(snake), tuple(apple))

        if state_key not in self.q_table:
            self.q_table[state_key] = {"straight": 0.0, "left": 0.0, "right": 0.0}

        directions = {
            "straight": (0, 1),
            "left": (-1, 0),
            "right": (1, 0),
        }

        best_action = "straight"
        best_score = float('-inf')

        for action_name, (dx, dy) in directions.items():
            head = snake[0]
            new_head = (head[0] + dx, head[1] + dy)
            new_snake = [new_head] + snake[:-1]

            if self._is_collision(new_snake):
                score = float('-inf')
            else:
                q_val = self.q_table[state_key][action_name]
                next_bio = self.adapter.get_output(
                    snake=new_snake,
                    apple=apple,
                    gridsize=self.grid_size,
                )
                score = q_val + 0.01 * next_bio

            if score > best_score:
                best_score = score
                best_action = action_name

        if random.random() < 0.05:
            valid = [a for a, (dx, dy) in directions.items()
                     if not self._is_collision([(snake[0][0]+dx, snake[0][1]+dy)] + snake[:-1])]
            if valid:
                best_action = random.choice(valid)

        return directions[best_action]

    def update(self, ate_apple, reward_value=10.0):
        """Update after a move."""
        if self.last_state is None:
            return

        snake, apple = self.last_state
        state_key = (tuple(snake), tuple(apple))

        reward = reward_value if ate_apple else -0.1

        self.adapter.get_output(
            snake=snake,
            apple=apple,
            gridsize=self.grid_size,
        )

        if state_key not in self.q_table:
            self.q_table[state_key] = {"straight": 0.0, "left": 0.0, "right": 0.0}

        if ate_apple:
            self.adapter.reward()
        else:
            self.adapter.punish()

        self.total_score += reward
        self.step_count += 1

    def on_death(self):
        """Handle death."""
        if self.last_state is None:
            return
        snake, apple = self.last_state
        self.adapter.get_output(
            snake=snake,
            apple=apple,
            gridsize=self.grid_size,
        )
        self.adapter.punish()
        self.total_score -= 10

    def reset(self):
        """Reset."""
        self.adapter.reset()
        self.q_table.clear()
        self.last_state = None
        self.step_count = 0
        self.total_score = 0

    def _is_collision(self, new_snake):
        head = new_snake[0]
        width, height = GRID_SIZE_MAP[self.grid_size]
        if head[0] < 0 or head[0] >= width or head[1] < 0 or head[1] >= height:
            return True
        return head in new_snake[1:]

    def _safe_make_apple(self, snake):
        """Generate apple not on snake."""
        width, height = GRID_SIZE_MAP[self.grid_size]
        while True:
            apple = (random.randint(0, width-1), random.randint(0, height-1))
            if apple not in snake:
                return apple

    def get_stats(self):
        weights = self.adapter.weights
        active = weights > 0
        return {
            "mean_weight": float(weights[active].mean()) if active.any() else 0,
            "min_weight": float(weights[active].min()) if active.any() else 0,
            "max_weight": float(weights[active].max()) if active.any() else 0,
            "n_active": int(active.sum()),
            "n_total": len(weights),
            "total_score": self.total_score,
            "steps": self.step_count,
            "q_states": len(self.q_table),
        }


# Quick test
def _safe_apple(snake, grid_size="small"):
    width, height = GRID_SIZE_MAP[grid_size]
    while True:
        apple = (random.randint(0, width-1), random.randint(0, height-1))
        if apple not in snake:
            return apple

if __name__ == "__main__":
    agent = FruitFlyAgent(grid_size="small", seed=1)
    snake = [(5, 5), (4, 5), (3, 5)]
    apple = _safe_apple(snake)
    ate = 0
    deaths = 0

    for i in range(200):
        d = agent.get_direction(snake, apple)
        head = snake[0]
        new_head = (head[0]+d[0], head[1]+d[1])
        new_snake = [new_head] + snake[:-1]

        ate_apple = (new_head == apple)
        if ate_apple:
            apple = _safe_apple(new_snake)
            snake = new_snake + [snake[-1]]
            ate += 1
        else:
            snake = new_snake

        agent.update(ate_apple)

        if snake[0] in snake[1:] or not (0 <= snake[0][0] < 10 and 0 <= snake[0][1] < 10):
            agent.on_death()
            deaths += 1
            snake = [(5, 5), (4, 5), (3, 5)]
            apple = _safe_apple(snake)
            agent.reset()
            ate = 0

        if i % 40 == 0:
            s = agent.get_stats()
            print(f"Step {i:3d}: score={ate:2d} Q={s['q_states']:3d} reward={s['total_score']:+7.1f}")

    print(f"\nFinal: {ate} apples, {deaths} deaths")
    print(f"Stats: {agent.get_stats()}")
