"""rewritten by a human"""



import Algorithms as sn

# Grid configuration
sn.GRID_SIZE = (4, 4)
sn.SQUARE_SIZE = (
    sn.RESOLUTION[0] / 4,
    sn.RESOLUTION[1] / 4
)

# Training configuration
sn.EPOCHS = 100
sn.GAMMA = 0.1
sn.EPSILON = 0.1
sn.SPEED = 10

# Q learning agent
sn.agent = sn.st.Qlearning()

# Initialize game state
sn.score = 0
sn.gamesPlayed = 0
sn.gameTotal = 0
sn.snake = [(2, 2)]
sn.apple = ()
sn.direction = (0, 1)
sn.state = False
sn.gameOver = False
sn.reset = False

# Start training
sn.run(True)
qlearning = sn.agent.scoreHistory.copy(deep=True)
sn.reset_game()






# Double Q learning agent

import Algorithms as sn
sn.reset_game()
# Grid configuration
sn.GRID_SIZE = (4, 4)
sn.SQUARE_SIZE = (
    sn.RESOLUTION[0] / 4,
    sn.RESOLUTION[1] / 4
)

# Training configuration
sn.EPOCHS = 100
sn.GAMMA = 0.1
sn.EPSILON = 0.1
sn.SPEED = 10

# Select agent
sn.agent = sn.st.DoubleQlearning()

# Initialize game state
sn.score = 0
sn.gamesPlayed = 0
sn.gameTotal = 0
sn.snake = [(2, 2)]
sn.apple = ()
sn.direction = (0, 1)
sn.state = False
sn.gameOver = False
sn.reset = False

# Start training
sn.run(True)
DoubleQlearning = sn.agent.scoreHistory.copy(deep=True)
sn.reset_game()



# this is the one for the huristic agent 

# Grid configuration
sn.GRID_SIZE = (4, 4)
sn.SQUARE_SIZE = (
    sn.RESOLUTION[0] / 4,
    sn.RESOLUTION[1] / 4
)

# Distance  Heuristic agent
sn.EPOCHS = 100
sn.GAMMA = 0.1
sn.EPSILON = 0.1
sn.SPEED = 10

# Select agent
sn.agent = sn.st.player()

# Initialize game state
sn.score = 0
sn.gamesPlayed = 0
sn.gameTotal = 0
sn.snake = [(2, 2)]
sn.apple = ()
sn.direction = (0, 1)
sn.state = False
sn.gameOver = False
sn.reset = False

# Start training
sn.run(True)
DistanceHeuristic = sn.agent.scoreHistory.copy(deep=True)






# plot surece 
# https://www.geeksforgeeks.org/data-visualization/box-plot-in-python-using-matplotlib/

# final_score = game_history["score"].iloc[-1]
# get final scores
DistanceHeuristic.game_history["score"].iloc[-1]
qlearning.game_history["score"].iloc[-1]
DoubleQlearning.game_history["score"].iloc[-1]

