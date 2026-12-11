"""How to use the FruitFly agent in the snake game.

Drop this into your existing codebase. The agent works but needs a different
learning strategy to navigate effectively.
"""
import sys
sys.path.insert(0, '/Users/joshua/Downloads/Snake-bot--main/fly-connectome-learning')

# Option 1: Use the agent directly (standalone)
from fly_connectome_agent import FruitFlyAgent

agent = FruitFlyAgent(grid_size="small", seed=1)

# In your game loop:
# direction = agent.get_direction(snake, apple)
# snake = move_snake(snake, direction)
# agent.on_reward(ate_apple=True)  # or False
# agent.on_death()  # when snake dies


# ============================================================
# Option 2: Integrate with your existing problems.py player class
# ============================================================
# Add this to problems.py AFTER the player class definition:

"""
import sys
sys.path.insert(0, '/Users/joshua/Downloads/Snake-bot--main/fly-connectome-learning')
from flylearn import ConnectomeSnakeAdapter

GRID_SIZE_MAP = {
    "small": (10, 10),
    "medium": (20, 20),
    "large": (30, 30),
    "extra large": (40, 40),
}

class FruitFly(player):
    def __init__(self, agentType=None, averageScore=0, name=None, grid_size="small"):
        super().__init__(agentType="FruitFly", averageScore=averageScore, name=name)
        self.adapter = ConnectomeSnakeAdapter(gridsizes=GRID_SIZE_MAP, seed=1)
        self.grid_size = grid_size
        self.last_state = None
        
    def getDirection(self):
        if not self.snakeHistory or not self.snakeHistory[-1] or not self.appleHistory:
            return (0, 1)
        
        snake = self.snakeHistory[-1]
        apple = self.appleHistory[-1]
        
        # Encode current state
        current = self.adapter.get_output(snake=snake, apple=apple, gridsize=self.grid_size)
        self.last_state = (list(snake), apple)
        
        # Try all directions
        directions = {"straight": (0,1), "left": (-1,0), "right": (1,0)}
        best_action = "straight"
        best_response = float('-inf')
        
        for name, (dx, dy) in directions.items():
            head = snake[0]
            new_head = (head[0]+dx, head[1]+dy)
            new_snake = [new_head] + snake[:-1]
            
            if self._is_collision(new_snake):
                response = float('-inf')
            else:
                response = self.adapter.get_output(snake=new_snake, apple=apple, gridsize=self.grid_size)
            
            if response > best_response:
                best_response = response
                best_action = name
        
        return directions[best_action]
    
    def on_reward(self, ate_apple):
        if self.last_state:
            snake, apple = self.last_state
            self.adapter.get_output(snake=snake, apple=apple, gridsize=self.grid_size)
            if ate_apple:
                self.adapter.reward()
            else:
                self.adapter.punish()
    
    def on_death(self):
        if self.last_state:
            snake, apple = self.last_state
            self.adapter.get_output(snake=snake, apple=apple, gridsize=self.grid_size)
            self.adapter.punish()
    
    def reset(self):
        self.adapter.reset()
        self.last_state = None
    
    def _is_collision(self, new_snake):
        head = new_snake[0]
        width, height = GRID_SIZE_MAP[self.grid_size]
        if head[0] < 0 or head[0] >= width or head[1] < 0 or head[1] >= height:
            return True
        return head in new_snake[1:]
"""


# ============================================================
# Option 3: Make it actually learn (hybrid approach)
# ============================================================
# The mushroom body alone can't navigate. Combine it with Q-learning:

"""
class HybridFly(player):
    '''Uses the connectome for state encoding + Q-learning for decisions.'''
    
    def __init__(self, agentType=None, averageScore=0, name=None, grid_size="small"):
        super().__init__(agentType="HybridFly", averageScore=averageScore, name=name)
        self.adapter = ConnectomeSnakeAdapter(gridsizes=GRID_SIZE_MAP, seed=1)
        self.grid_size = grid_size
        self.q_table = {}
        self.alpha = 0.1  # Q-learning rate
        self.gamma = 0.9  # discount factor
        
    def getDirection(self):
        if not self.snakeHistory or not self.snakeHistory[-1] or not self.appleHistory:
            return (0, 1)
        
        snake = self.snakeHistory[-1]
        apple = self.appleHistory[-1]
        
        # Use connectome to get a "biological" signal
        bio_signal = self.adapter.get_output(snake=snake, apple=apple, gridsize=self.grid_size)
        
        # Encode state for Q-learning
        state_key = (tuple(snake), tuple(apple))
        if state_key not in self.q_table:
            self.q_table[state_key] = {"straight": 0.0, "left": 0.0, "right": 0.0}
        
        # Combine biological signal with Q-values
        directions = {"straight": (0,1), "left": (-1,0), "right": (1,0)}
        best_action = "straight"
        best_score = float('-inf')
        
        for name, (dx, dy) in directions.items():
            head = snake[0]
            new_head = (head[0]+dx, head[1]+dy)
            new_snake = [new_head] + snake[:-1]
            
            if self._is_collision(new_snake):
                score = float('-inf')
            else:
                # Combine Q-value with biological signal
                q_val = self.q_table[state_key][name]
                # Encode next state through connectome
                next_bio = self.adapter.get_output(snake=new_snake, apple=apple, gridsize=self.grid_size)
                score = q_val + 0.1 * next_bio  # weight biological signal lightly
            
            if score > best_score:
                best_score = score
                best_action = name
        
        return directions[best_action]
    
    def update_q(self, state_key, action, reward, next_state_key):
        if state_key not in self.q_table:
            self.q_table[state_key] = {"straight": 0.0, "left": 0.0, "right": 0.0}
        if next_state_key not in self.q_table:
            self.q_table[next_state_key] = {"straight": 0.0, "left": 0.0, "right": 0.0}
        
        old_q = self.q_table[state_key][action]
        next_max = max(self.q_table[next_state_key].values())
        new_q = old_q + self.alpha * (reward + self.gamma * next_max - old_q)
        self.q_table[state_key][action] = new_q
        
        # Also update the connectome
        if hasattr(self, 'last_state'):
            snake, apple = self.last_state
            self.adapter.get_output(snake=snake, apple=apple, gridsize=self.grid_size)
            if reward > 0:
                self.adapter.reward()
            else:
                self.adapter.punish()
    
    def on_reward(self, ate_apple):
        if self.last_state:
            snake, apple = self.last_state
            state_key = (tuple(snake), tuple(apple))
            # ... update logic ...
    
    def reset(self):
        self.adapter.reset()
        self.q_table.clear()
"""


# ============================================================
# Key insight: The connectome is a STATE ENCODER, not a decision maker
# ============================================================
# 
# The mushroom body's job is to turn a grid state into a unique neural pattern.
# That pattern can then be used by a learning algorithm (Q-learning, RL, etc.)
# to make decisions.
#
# Think of it like this:
#   Grid state → [Connectome] → Neural pattern → [Learning algorithm] → Decision
#
# The connectome provides rich, high-dimensional encoding.
# The learning algorithm provides the actual navigation intelligence.
#
# This is how a real fly works too:
#   Odor → [Mushroom Body] → KC pattern → [Output neurons] → Behavior
#   The mushroom body doesn't "decide" — it encodes. The output neurons learn
#   to associate patterns with rewards.
