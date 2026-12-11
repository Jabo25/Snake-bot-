import threading
import random
import pandas as pd
import tkinter as tk
# import keyboard
import time
import problems as st


"""this file was hand written 3 times, but AI did happen"""
"""to add spinning locks to the run function--thread debuging isn't fun"""
# Timeout :( (0:00:10)! 
# Thread 0x0000007011007000 (most recent call first):
#   File "/Users/joshua/Downloads/Snake-bot--main/problems.py", line 439 in getDirection
#   File "/Users/joshua/Downloads/Snake-bot--main/Algorithms.py", line 85 in getDirection


# set environment constants
GRID_SIZE = (4,4)
RESOLUTION = (600,600)
SQUARE_SIZE = (RESOLUTION[0]/(GRID_SIZE[0]),RESOLUTION[1]/(GRID_SIZE[1])) #body seg size
SPEED = 0
EPOCHS = 100
EPSILON = 1
GAMMA = 0
#make screen appear
SNAKE_COLOR = "#00FF00"
FOOD_COLOR = "#FF0000"
BG_COLOR = "#000000"
gameTotal = 0
show = True
window = tk.Tk()
window.title("Snake Game")
window.resizable(False, False)
label = tk.Label(window, text=f"Score: {0} game total:{0} ", font=("Consolas", 20))
label.pack()
canvas = tk.Canvas(window, bg=BG_COLOR, height=RESOLUTION[1], width=RESOLUTION[0])
canvas.pack()
canvas_rects = {}
apple_rect_id = None
show = False



reset = False # tells game to reset in the game loop. 
#game controller (stores current vars agent stores curr + past vars)


snake = [(GRID_SIZE[0]/2, GRID_SIZE[1]/2)]
tail = snake[-1]
apple = ()
score = 0
direction = (0,1)
gamesPlayed = 0

#extra statistics for the snake
agent = st.player() #agent type is set in demo.py #make player object

#reset environment/restart game vars(locks)
state = False
gameOver = False

#takes keyboard inputa and moves the snake
def getDirection(event):
    global direction, agent
    if(direction == "up"):
        if event.keysym == "Left" and direction != (1, 0):
            direction = (-1, 0)
        elif event.keysym == "Right" and direction != (-1, 0):
            direction = (1, 0)
        elif event.keysym == "Up" and direction != (0, 1):
            direction = (0, -1)
        elif event.keysym == "Down" and direction != (0, -1):
            direction = (0, 1)
        
    direction = agent.getDirection()
    return direction

#modes the snake in most recent direction
def moveSnake(snake_clone, dir_clone):
    global snake, direction, tail


    head = snake[0]
    tail = snake[-1]
    snake.pop()
    snake.insert(0, (head[0]+direction[0], head[1]+direction[1]))
    # if(show):
        # renderSnake(snake[0][0],snake[0][1], False)
    return snake

    
#this function checks for collisions which would end the game  
def collisionCheck(snake_clone):
    global gameTotal
    global snake
    if(snake_clone == None):
        snake_clone = snake
    collision = False
    for index, x in enumerate(snake_clone):
        if index != 0:
            if snake_clone[0] == x:
                collision = True
    if snake_clone[0][0] < 0 or snake_clone[0][0] >= GRID_SIZE[0] or snake_clone[0][1] < 0 or snake_clone[0][1] >= GRID_SIZE[1]:
        collision = True
    elif len(snake) >= GRID_SIZE[0]*GRID_SIZE[1]:
        collision == True
    
    if collision == True:
        gameTotal = gameTotal+1
        print("game over", gameTotal)
    return collision
            
#generates a new apple            
def makeApple():
    global apple
    while True:
        if(len(snake)== GRID_SIZE[0]*GRID_SIZE[1]):
            break
        elif(len(snake)>GRID_SIZE[0]*GRID_SIZE[1]):
            raise RuntimeError("this is an error in the make appple function since the apple has no home")
        apple = (random.randint(0, GRID_SIZE[0]-1), random.randint(0, GRID_SIZE[1]-1))
        if apple not in snake:
            break
    agent.AppleList.append(apple)


#has eaten an apple and gets score
def hasEaten(snake_copy):
    global snake, apple, tail, score, stepCount
    if snake_copy == None:
        if snake[0] == apple:
            snake.append(tail)
            if len(snake) >= GRID_SIZE[0]*GRID_SIZE[1]:
                print("you won")
            else:
                makeApple()
                score = score+10 
                stepCount = 0
        else:
            stepCount = stepCount+1
            # renderSnake(tail[0],tail[1], True) #this is left code from old snake renderer I made that AI interfaced to the GUI for me 
        return stepCount, score
    else:
        if snake_copy[0] == apple:
            return True
        else:
            return False
            
#initialize to starting state
def start():
    global tail, snake, apple, score, direction, plot, stepCount, reset
    snake.append((GRID_SIZE[0]/2, GRID_SIZE[1]/2))
    while(len(snake) != 0):
        snake.pop()
    snake.append((GRID_SIZE[0]/2, GRID_SIZE[1]/2))
    tail = snake[-1]
    score = 0
    direction = (0,1)
    makeApple()
    agent.addStats(snake, apple, stepCount, score, direction)
    snake = [(GRID_SIZE[0] / 2, GRID_SIZE[1] / 2)]
    tail = snake[-1]
    score = 0
    direction = (0, 1)
    stepCount = 0
    reset = False # when start game is presssed finishes reset. 


#game loop I wrote this but --  AI added the top_event.is_set(): to replace  broken spinning locks. 
def run(first, stop_event):
    global state, x, y, snake, apple, score, gameOver, direction, stepCount, plot, reset
    if first:
        start()
        first = False
    while not stop_event.is_set():
        st.EPSILON = EPSILON
        st.GAMMA = GAMMA
        #position initialized
        getDirection("up") #gets direction using initial position from start
        resetSkip = False
        i = 0
        while reset and not stop_event.is_set():
            resetSkip = True
            i += 1
            if i == 1000:
                break

        if stop_event.is_set():
            break
        if(state == False and resetSkip == False and not reset):
            previous_head = snake[0] #ai debugger

            moveSnake(None, None) #render part done here
            stepCount, score = hasEaten(None) #eats apple gets score
            gameOver = collisionCheck(None)
            state = True
        if state == True and resetSkip == False and not reset:
            state = False
        agent.addStats(snake, apple, stepCount, score, direction)# snake moves from get direction so you add stats, but i never move the snake 
        while gameOver == True and resetSkip == False and not stop_event.is_set():
            if gameTotal < EPOCHS:
                print("final score", score, snake[0])
                print("\n\n")
                agent.gameOver()
                start()
                gameOver = False
            else:
                stop_event.wait(0.01)

        if stop_event.is_set():
            break
        if resetSkip and not reset:
            start()
            resetSkip = False
        time.sleep(0)




        
#resets training and everything back to its original state. 
def reset_game():
    global GRID_SIZE, RESOLUTION, SQUARE_SIZE, SPEED, reset, score, direction, gamesPlayed, gameTotal, show, window, label, canvas, snake, tail, apple
    SPEED = 100
    gameTotal = 0
    score = 0
    reset = True
    agent.resetPlayer() #this was a big redundancy headache i neeed to fix



stepCount = 0




# Only one thread at a time can work with the shared game state.
# import faulthandler

# faulthandler.dump_traceback_later(10, repeat=True)

# pip3 install plot
#pip3 install pandas
# pip3 install keyboard
# set environment constants
