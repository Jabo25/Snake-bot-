"""Player agent that uses Algorithms.py's grid size for collision detection.

Provides a getDirection() method that waits for keyboard input (arrow keys)
via a background pynput listener, then returns the direction.  If no keyboard
input is available it falls back to a distance-heuristic that correctly checks
against the real GRID_SIZE.
"""
import threading
import random
import pandas as pd
import matplotlib.pyplot as plt

import Algorithms as sn  # <-- correct GRID_SIZE


class Player:
    """Agent with correct collision detection and keyboard input support."""

    def __init__(self, agentType=None, averageScore=0, name=None):
        self.agentType = agentType
        self.averageScore = averageScore
        self.finalScoreList = []
        self.totalGames = 0
        self.GameHistory = []
        self.Name = name
        self.type = "player"

        self.df = pd.DataFrame()

        self.snakeHistory = []
        self.appleHistory = []
        self.stepsSinceLastApple = []
        self.scoreHistory = []
        self.stepCount = 0
        self.directionHistory = []
        self.AppleList = []
        self.gameTotal = 0
        self.FinalScore = 0

        self.fig, self.ax = plt.subplots(figsize=(3, 2), dpi=80)
        (self.line,) = self.ax.plot([], [], label="Score")
        self.ax.set_title("Score")
        self.ax.set_xlabel("Game")
        self.ax.set_ylabel("Score")
        self.norm = "l1"

        # Keyboard input support
        self._cond = threading.Condition()
        self._keyboard_direction = None
        self._keyboard_listener = None

    # ------------------------------------------------------------------
    # Movement / collision (uses Algorithms.GRID_SIZE — the CORRECT one)
    # ------------------------------------------------------------------

    def _moveSnake(self, snake_clone, dir_clone):
        """Simulate one move on a copy of the snake."""
        snake_clone = snake_clone.copy()
        head = snake_clone[0]
        tail = snake_clone[-1]
        snake_clone.pop()
        snake_clone.insert(0, (head[0] + dir_clone[0], head[1] + dir_clone[1]))
        return snake_clone

    def _collisionCheck(self, snake_clone):
        """Check for wall or self collision using the REAL GRID_SIZE."""
        if snake_clone is None:
            return False
        snake_clone = snake_clone.copy()
        collision = False
        for index, x in enumerate(snake_clone):
            if index != 0 and snake_clone[0] == x:
                collision = True
        # NOTE: uses sn.GRID_SIZE (from Algorithms.py), NOT problems.GRID_SIZE
        if snake_clone[0][0] < 0 or snake_clone[0][0] >= sn.GRID_SIZE[0] \
           or snake_clone[0][1] < 0 or snake_clone[0][1] >= sn.GRID_SIZE[1]:
            collision = True
        return collision

    def _getDistance(self, direction):
        apple = self.appleHistory[-1]
        snake = self.snakeHistory[-1][0]
        snake = (snake[0] + direction[0], snake[1] + direction[1])
        if self.norm == "L1":
            return abs(snake[0] - apple[0]) + abs(snake[1] - apple[1])
        elif self.norm == "L2":
            return (abs(snake[0] - apple[0]) ** 2 +
                    abs(snake[1] - apple[1]) ** 2)
        else:
            return max(abs(snake[0] - apple[0]), abs(snake[1] - apple[1]))

    # ------------------------------------------------------------------
    # getDirection — waits for keyboard input, then returns direction
    # ------------------------------------------------------------------

    def getDirection(self):
        """Wait for keyboard input (arrow keys), then return direction.

        Blocks until a keyboard listener sets a direction via onKeyPress().
        Falls back to distance-heuristic if no keyboard input is available.
        """
        # Try to get keyboard direction (blocks if using pynput listener)
        direction = None
        with self._cond:
            if self._keyboard_direction is not None:
                direction = self._keyboard_direction
                self._keyboard_direction = None
            else:
                # Wait for keyboard input (blocks until notify())
                self._cond.wait(timeout=0.01)
                if self._keyboard_direction is not None:
                    direction = self._keyboard_direction
                    self._keyboard_direction = None

        if direction is not None:
            return direction

        # Fallback: pick direction closest to apple that avoids collision
        if not self.snakeHistory or not self.snakeHistory[-1]:
            return (0, 1)

        snake = self.snakeHistory[-1]
        direction = self.directionHistory[-1]
        inverseDir = (direction[0] * -1, direction[1] * -1)

        options = []
        directionList = []

        # Only consider forward, left, right (never reverse)
        for d in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            if d == inverseDir:
                continue
            snake_copy = self._moveSnake(snake, d)
            if not self._collisionCheck(snake_copy):
                options.append(self._getDistance(d))
                directionList.append(d)

        if len(options) == 0:
            return direction  # stuck, keep going

        best_idx = options.index(min(options))
        return directionList[best_idx]

    # ------------------------------------------------------------------
    # Statistics / lifecycle
    # ------------------------------------------------------------------

    def addStats(self, snake, apple, stepCount, score, direction):
        self.snakeHistory.append(snake)
        self.appleHistory.append(apple)
        self.stepsSinceLastApple.append(stepCount)
        self.scoreHistory.append(score)
        self.directionHistory.append(direction)

    def resetPlayer(self):
        self.snakeHistory.clear()
        self.appleHistory.clear()
        self.stepsSinceLastApple.clear()
        self.scoreHistory.clear()
        self.directionHistory.clear()

    def gameOver(self):
        if len(self.scoreHistory) != 0:
            self.finalScoreList.append(self.scoreHistory[-1])

        self.df = pd.DataFrame({
            "snake": self.snakeHistory,
            "apple": self.appleHistory,
            "stepsSinceLastApple": self.stepsSinceLastApple,
            "score": self.scoreHistory,
            "direction": self.directionHistory,
        })
        self.GameHistory.append(self.df)
        self.df = pd.DataFrame()
        self.gameTotal += 1
        self.FinalScore = 0
        self.resetPlayer()

    # ------------------------------------------------------------------
    # Keyboard input
    # ------------------------------------------------------------------

    def start_keyboard_listener(self):
        """Start a background thread that captures arrow key input."""
        try:
            from pynput import keyboard as pynput_keyboard
        except ImportError:
            return  # pynput not installed; keyboard input disabled
        if self._keyboard_listener is not None:
            return

        KEY_MAP = {
            'up': (0, -1),
            'down': (0, 1),
            'left': (-1, 0),
            'right': (1, 0),
        }

        def _on_press(key):
            try:
                key_name = key.name.lower()
            except AttributeError:
                return
            if key_name in KEY_MAP:
                with self._cond:
                    self._keyboard_direction = KEY_MAP[key_name]
                    self._cond.notify()

        self._keyboard_listener = pynput_keyboard.Listener(
            on_press=_on_press
        )
        self._keyboard_listener.start()

    def stop_keyboard_listener(self):
        """Stop the background keyboard listener."""
        if self._keyboard_listener is not None:
            self._keyboard_listener.stop()
            self._keyboard_listener = None

    def onKeyPress(self, event):
        """Call from tkinter key binding to set direction via keyboard."""
        with self._cond:
            self._keyboard_direction = event
            self._cond.notify()
