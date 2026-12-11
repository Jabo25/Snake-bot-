"""rewritten by a human"""


import matplotlib.pyplot as plt
import numpy as np
import Algorithms as sn
import threading

import copy
import threading
import time
import Algorithms as sn

import contextlib
import io
import re

# Had something else deal with multi threading for me
# It was only getting 50% of the scores recorded on the snake game. 
# Refuses to run on one thread.
def run_agent_training(agent, epochs=10000, grid_size=(4, 4), gamma=0.1, epsilon=0.1, speed=10):
    # human coded section of the function
    sn.reset_game()
    sn.GRID_SIZE = grid_size
    sn.SQUARE_SIZE = (sn.RESOLUTION[0] / grid_size[0], sn.RESOLUTION[1] / grid_size[1],)
    sn.EPOCHS = epochs
    sn.GAMMA = gamma
    sn.EPSILON = epsilon
    sn.SPEED = speed
    sn.agent = agent
    sn.score = 0
    sn.gamesPlayed = 0
    sn.gameTotal = 0
    sn.snake = [(grid_size[0] // 2, grid_size[1] // 2)]
    sn.apple = ()
    sn.direction = (0, 1)
    sn.state = False
    sn.gameOver = False
    sn.reset = False


    # ai refactored part of code to fix thread issues -- making a new thread wasn't enough
    log_buffer = io.StringIO()
    stop_event = threading.Event()
    with contextlib.redirect_stdout(log_buffer):
        worker = threading.Thread(target=sn.run, args=(True, stop_event), daemon=True)
        worker.start()

        while sn.gameTotal < epochs:
            time.sleep(0.01)

        stop_event.set()
        worker.join(timeout=5)


    # ai refactored part of code to fix thread issues -- making new a thread wasn't enough
    raw_logs = log_buffer.getvalue()
    scores = [int(m) for m in re.findall(r"final score\s+(-?\d+)", raw_logs)]
    return scores

qlearning = run_agent_training(sn.st.Qlearning(), epochs=2000)
DoubleQlearning = run_agent_training(sn.st.DoubleQlearning(), epochs=2000)
DistanceHeuristic = run_agent_training(sn.st.player(), epochs=2000)

DistanceHeuristic_scores = list(DistanceHeuristic)
qlearning_scores = list(qlearning)
DoubleQlearning_scores = list(DoubleQlearning)

# remove none vals
DistanceHeuristic_scores = [x for x in DistanceHeuristic if x is not None]
qlearning_scores = [x for x in qlearning if x is not None]
DoubleQlearning_scores = [x for x in DoubleQlearning if x is not None]


# plot source with some modifications
# https://www.geeksforgeeks.org/data-visualization/box-plot-in-python-using-matplotlib/
fig = plt.figure(figsize =(10, 7))
ax = fig.add_subplot(111)
bp = ax.boxplot(
    d,
    notch=False,       # rectangular boxes instead of pinched notches
    patch_artist=True, # allows coloring the boxes
    vert=False,        # horizontal boxes
    tick_labels=["greedy", "q-learn", "double q learn"],
)

colors = ['#0000FF', '#00FF00','#FFFF00', '#FF00FF']

bp = ax.boxplot(d, patch_artist=True, notch=True, vert=False)
ax.set_yticks([1, 2, 3])
ax.set_yticklabels(['greedy', 'q-learn', 'double q learn']) 
plt.title("Snake Box Plots")
ax.get_xaxis().tick_bottom()
ax.get_yaxis().tick_left()

# gets the moving averageo of the lines
def moving_average(average_width, list):
    moving_average = []
    for i in range(len(list)-average_width+1):
        moving_average.append(sum(list[i:i + average_width]) / average_width)

    return moving_average.copy()


DistanceHeuristic_scores_MA =  moving_average(1000000, DistanceHeuristic_scores)
qlearning_scores_MA =  moving_average(1000000, qlearning_scores)
DoubleQlearning_scores_MA =  moving_average(1000000, DoubleQlearning_scores)



# plot source with some modifications
# https://www.geeksforgeeks.org/python/line-chart-in-matplotlib-python/
import matplotlib.pyplot as plt
plt.figure(figsize=(10, 6))

for label, series in [
    ("Q-learning", qlearning_scores_MA),
    ("Double Q-learning", DoubleQlearning_scores_MA),
    ("Distance heuristic", DistanceHeuristic_scores_MA),
]:
    if series:
        plt.plot(
            range(len(series)),
            series,
            marker="o" if len(series) == 1 else None,
            label=label,
        )
plt.ylabel("Score Moving Average")
plt.xlabel("game total")

plt.title("1000 Game Moving Average")
plt.legend()
plt.show()
