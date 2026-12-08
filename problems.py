#this will be renamed to assist with the player agent. 
#through inheretence, the player object type will be modified to deal with new algorithms. 
#the inhereted class will be an algorithm object which is going to be a player atruibute
import threading
import multiprocessing
import pandas as pd
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import ttk
from tkinter import * 
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import (FigureCanvasTkAgg, 
                                               NavigationToolbar2Tk)
# import keras
# import numpy as np
# import tensorflow as tf
# from keras import layers
# qf

import random
root = tk.Tk()
#maybe make an object called a game to store the local game stats. 

# set environment constants
GRID_SIZE = (4,4)
RESOLUTION = (600,600)
SQUARE_SIZE = (RESOLUTION[0]/(GRID_SIZE[0]),RESOLUTION[1]/(GRID_SIZE[1])) #body seg size
SPEED = 100
EPOCHS = 100
EPSILON = 1
GAMMA = 0



#modes the snake in most recent direction
def moveSnake(snake_clone1, dir_clone1):
        snake_clone = snake_clone1.copy()
        dir_clone = dir_clone1

        head = snake_clone[0]
        tail = snake_clone[-1]
        tail = snake_clone[-1]
        snake_clone.pop()
        snake_clone.insert(0, (head[0]+dir_clone[0], head[1]+dir_clone[1]))
        return snake_clone


#this function checks for collisions which would end the game  
def collisionCheck(snake_clone1):
    snake_clone = snake_clone1.copy()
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

    return collision

apple = ()
#has eaten an apple and gets score
def hasEaten(snake_copy, apple):
    if snake_copy[0] == apple:
        return True
    else:
        return False
    
    # 200 at 5000 400 max 10k


# 20 sewcs second 2000
class player: 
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
        self.appleHistory = []  # Stores apple at target time step
        self.stepsSinceLastApple = []
        self.scoreHistory = []
        self.stepCount = 0
        self.directionHistory = []
        # self.foodDistance = []
        self.AppleList = []  # Stores apple each time it is generated
        EPSILON = 0.3
        self.gameTotal = 0
        self.FinalScore = 0  # Stores apple each time it is generated

        #fun test
        # self.fig, self.ax = plt.subplots()
        self.fig, self.ax = plt.subplots(figsize=(3, 2), dpi=80)
        (self.line,) = self.ax.plot([], [], label="Score")

        # 3. Setup static labels once
        self.ax.set_title("Score")
        self.ax.set_xlabel("Game")
        self.ax.set_ylabel("Score")
        self.norm = "l1"
        # plt.show(block=False)

    def addStats(self, snake, apple, stepCount, score, direction):
        # global df, snakeHistory, appleHistory, stepsSinceLastApple, score, stepCount, directionHistory, direction, snake, apple 
        self.snakeHistory.append(snake)
        self.appleHistory.append(apple)
        self.stepsSinceLastApple.append(stepCount)
        self.scoreHistory.append(score)
        self.directionHistory.append(direction)
        # self.foodDistance.append(abs(snake[0][0]-apple[0]) + abs(snake[0][1]-apple[1]))
        
    def resetPlayer(self):
        self.snakeHistory.clear()
        self.appleHistory.clear()
        self.stepsSinceLastApple.clear()
        self.scoreHistory.clear()
        self.directionHistory.clear()
        # self.foodDistance.clear()

    def getDistance(self,direction):
        apple = self.appleHistory[-1]
        snake = self.snakeHistory[-1][0]        
        snake = (snake[0]+direction[0], snake[1]+direction[1])
        # return abs(abs(snake[0]-apple[0])**2 + abs(snake[1]-apple[1])**2)
        if self.norm == "L1":
            return abs(abs(snake[0] - apple[0]) +  abs(snake[1] - apple[1]))
        elif self.norm == "L2":
            return abs(abs(snake[0]-apple[0])**2 + abs(snake[1]-apple[1])**2)
        else:
            return max(abs(snake[0] - apple[0]), abs(snake[1] - apple[1]))

    def getDirection(self):
        # if(len(self.directionHistory) == 0):
        #     return (0,1)



        if not self.snakeHistory or not self.snakeHistory[-1]:
            return (0, 1)

        snake = self.snakeHistory[-1]
        direction = self.directionHistory[-1]
        inverseDir = (direction[0]*-1,direction[1]*-1)
        options = []
        InverseCase = True
        directionList = []#[(0,1), (0,-1), (1,0), (-1,0)]
        if(inverseDir != (0,1)):
            snake_copy = moveSnake(snake, (0,1))
            if(not collisionCheck(snake_copy)):
                options.append(self.getDistance((0,1)))
                directionList.append((0,1))
        if(inverseDir != (0,-1)):
            snake_copy = moveSnake(snake, (0,-1))
            if(not collisionCheck(snake_copy)):
                options.append(self.getDistance((0,-1)))
                directionList.append((0,-1))
        if(inverseDir != (1,0)):
            snake_copy = moveSnake(snake, (1,0))
            if(not collisionCheck(snake_copy)):
                options.append(self.getDistance((1,0)))
                directionList.append((1,0))
        if(inverseDir != (-1,0)):
            snake_copy = moveSnake(snake, (-1,0))
            if(not collisionCheck(snake_copy)):
                options.append(self.getDistance((-1,0)))
                directionList.append((-1,0))


           # consider right and left  IE
        
        min = 99999999999999
        for x,y in zip(options, directionList):
            if min> x:
                min = x
                direction = y
        if(len(options) == 0):
            return (0,1)
        return direction


    def gameOver(self):
        #make a plot of progress
        #print total scores
        #reset everything

        #what types of plots:
            # line plot
            # histogram of the scores
            # matplotlib.pyplot.plot(*args, scalex=True, scaley=True, data=None, **kwargs)[source]
        # 12.5 seconds with just this if
        if(len(self.scoreHistory) != 0):
            self.finalScoreList.append(self.scoreHistory[-1])

        # 
        self.df = pd.DataFrame(
                            {
                                "snake": self.snakeHistory,
                                "apple": self.appleHistory,
                                "stepsSinceLastApple": self.stepsSinceLastApple,
                                "score": self.scoreHistory,
                                "direction": self.directionHistory
                            }
                        )
        
        self.GameHistory.append(self.df)
       
        self.df = pd.DataFrame()
        self.gameTotal = self.gameTotal+1
        self.FinalScore = 0 #set final score to 0. 
# 18 seconds vs 15. secs--long = 26 secs vs 16 w new way
        # self.resetPlayer()#might cause major bug later
        # if len(self.scoreHistory) !=0:
            # if self.gameTotal % 10 == 0:
            # threading.Thread(target=self.makePlot).start()
                # self.makePlot()
            # self.makePlot()
        # self.resetPlayer()#resets the player at the end of the game new function might be needed here
        # else:
            # self.fig

        self.resetPlayer()

        # return self.makePlot()
        
        # pass

        # second 2000 = 30 seconds
        










# params:
#     1. Q(S, A)
#     2. alpha
#     3. Furure reward
#     4. discounted future reward (gama)
#     best action value pair of next state
#     immidiate reward
#     action value of curr state

#         Q_table[current_state, action] += learning_rate * 
#         (reward + discount_factor * np.max(Q_table[next_state]) - Q_table[current_state, action])

#     Q(S_t, A_t) ← Q(S_t, A_t) + α[R_(t+1) + γ max_a (Q(S_(t+1), a) - Q(S_t, A_t))]

# original q learning class
# class Qlearning(player):

#     # Reward (R ):                    R(x) = + or - 10 based on distance   --done
#     # State Value (V):                V(s) = max Q(s,a)  --done
#     # Action Value (Q):               Q(s,a) = E[R + γV(s')]      --done
#     # Q-Learning Update Equation:     Q(s,a) = Q(s,a) + α[R + γ  V(s) - Q(s,a)]


#     def __init__(self, agentType=None, averageScore=0, name=None):
#         super().__init__(agentType="Qlearning", averageScore=averageScore, name=name)
#         self.type = "Qlearning"
#         # Add any custom attributes you need here (e.g., tables, hyperparameters)            

#         # NEW KEY PAIR CODE: dictionary_capitals['State'] = 'SA pair'
#         self.Qtable = {} #makes a dictionary to store the q values
#         # modified to work with q table

#     def addStats(self, snake, apple, stepCount, score, direction):
#         # super().addStats(snake, apple, stepCount, score, direction)
#         super().addStats(snake, apple, stepCount, score, direction)




#             #data structure that stores values needed
#     class SA_Pair:
            
#         def __init__(self, left,right,straight):
#             #Values of actions 
#             self.left = left
#             self.right = right
#             self.straight = straight

    


            
#         def argMax(self,safeMoves, selfClass):
#             safe_directions = [
#                 direction
#                 for direction in ("left", "right", "straight")
#                 if direction in safeMoves
#             ]
#             if not safe_directions:
#                 print("no safe moves")
#                 return "straight" 
#             max_value = max(getattr(self, direction) for direction in safe_directions)
#             best_directions = [
#                 direction
#                 for direction in safe_directions
#                 if getattr(self, direction) == max_value
#             ]
#             if len(best_directions) > 1:
#                 print("is a tie")
#             return random.choice(best_directions)

    
            
#         # def argMax(self,safeMoves, selfClass):

#         #     if len(safeMoves) == 0:
#         #         print("no safe moves")
#         #         # return selfClass.GlobalToLocalDir(super(Qlearning, selfClass).getDirection())
#         #         return "straight" 

            
#         #     if self.left > self.right and self.left > self.straight and "left" in safeMoves:
#         #         print("not tie", self.left, "left", self.right, "right", self.straight, "straight")
#         #         # print("left: ", leftSafe, "right: ", rightSafe, "straight: ", straightSafe)
#         #         # return selfClass.GlobalToLocalDir(super(Qlearning, selfClass).getDirection())
#         #         return "left"
#         #     elif self.right > self.left and self.right > self.straight and "right" in safeMoves:
#         #         print("not tie ", self.right, "right", self.left, "left", self.straight, "straight")
#         #         # print("left: ", leftSafe, "right: ", rightSafe, "straight: ", straightSafe)
#         #         # return selfClass.GlobalToLocalDir(super(Qlearning, selfClass).getDirection())
#         #         return "right"
#         #     elif self.straight > self.left and self.straight > self.right and "straight" in safeMoves:
#         #         print("not tie ", self.straight, "straight", self.left, "left", self.right, "right")
#         #         # print("left: ", leftSafe, "right: ", rightSafe, "straight: ", straightSafe)
#         #         # return selfClass.GlobalToLocalDir(super(Qlearning, selfClass).getDirection())
#         #         return "straight"
#         #     else:

#         #         max_value = max(self.left, self.right, self.straight)
#         #         tied_directions = []
#         #         print("is a tie")

#         #         if self.left == max_value and "left" in safeMoves:
#         #             tied_directions.append("left")
#         #         if self.right == max_value and "right" in safeMoves:
#         #             tied_directions.append("right")
#         #         if self.straight == max_value and "straight" in safeMoves:
#         #             tied_directions.append("straight")
#         #                 # Handle ties
#         #                 #                 
#         #         if(self.straight == -10):
#         #             print(self.straight, "straight")
#         #             print(self.left, "left")
#         #             print(self.right, "right")
#         #             print(tied_directions)
#         #             print("\n")
#         #         if(len(tied_directions) == 0):
#         #             print("no safe directions")
#         #             # return selfClass.GlobalToLocalDir(super(Qlearning, selfClass).getDirection())
#         #             return "straight"
#         #         else:
#         #             # return selfClass.GlobalToLocalDir(super(Qlearning, selfClass).getDirection())
#         #             return random.choice(tied_directions)                                                             


    
#     # tells the agent if direction is left right or straight
#     def GlobalToLocalDir(self, newDirection):
#         if not self.directionHistory:
#             return "straight"

#         if(newDirection != (0,1) and newDirection != (0,-1) and newDirection != (1,0) and newDirection != (-1,0)):
#             raise ValueError("newDirection must be a valid direction tuple")
#         cur = self.directionHistory[-1]
#         if cur == newDirection:
#             return "straight"
#         if cur == (0,1):
#             if newDirection == (1,0):
#                 return "right"
#             elif newDirection == (-1,0):
#                 return "left"
#         elif cur == (0,-1):
#             if newDirection == (-1, 0):
#                 return "right"
#             elif newDirection == (1,0):
#                 return "left"
#         elif cur == (1,0):
#             if newDirection == (0, -1):
#                 return "right"
#             elif newDirection == (0, 1):
#                 return "left"
#         elif cur == (-1,0):
#             if newDirection == (0, 1):
#                 return "right"
#             elif newDirection == (0, -1):
#                 return "left"
#         print("going straight debug statement")
#         return "straight"


#     def LocalToGlobalDir(self, newDirection):
#         cur = self.directionHistory[-1]
#         if "straight" == newDirection:
#             return cur
#         if(newDirection != "left" and newDirection != "right"):
#             raise ValueError("newDirection must be 'left' or 'right'")
#         if cur == (0,1):
#             if newDirection == "right":
#                 return (1,0)
#             elif newDirection == "left":
#                 return (-1,0)
#         elif cur == (0,-1):
#             if newDirection == "right":
#                 return (-1, 0)
#             elif newDirection == "left":
#                 return (1,0)
#         elif cur == (1,0):
#             if newDirection == "right":
#                 return (0, -1)
#             elif newDirection == "left":
#                 return (0, 1)
#         elif cur == (-1,0):
#             if newDirection == "right":
#                 return (0, 1)
#             elif newDirection == "left":
#                 return (0, -1)
#         return cur


#     # value of current state not needed i think. V(s) = max Q(s,a)
#     def GetStateValue(self, snake):#--done

#         #get the Q value 
#         Q_value = self.Qtable.get((tuple(snake), tuple(self.appleHistory[-1]), snake[0]))

#         #if it is a new state, (None) and populate Q table
#         if(Q_value == None):
#             self.Qtable[(tuple(snake), tuple(self.appleHistory[-1]), snake[0])] =  self.__class__.SA_Pair(0,0,0)
#             Q_value = self.Qtable.get((tuple(snake), tuple(self.appleHistory[-1]), snake[0])) #

#         #return the max value 
#         return max(Q_value.right, Q_value.left, Q_value.straight) 

#         # might be a bug on the returnof the function here

    
#     #modified getDirection from super complex but works 100% of the time and lacks bug
#     def GetSafeMoves(self):
#         # if(len(self.directionHistory) == 0):
#         #     return (0,1)
#         if not self.snakeHistory or not self.snakeHistory[-1]:
#             return (0, 1)

#         snake = self.snakeHistory[-1]
#         direction = self.directionHistory[-1]
#         inverseDir = (direction[0]*-1,direction[1]*-1)
#         options = []
#         InverseCase = True


#         directionList = []#[(0,1), (0,-1), (1,0), (-1,0)]
#         if(inverseDir != (0,1)):
#             snake_copy = moveSnake(snake, (0,1))
#             if(not collisionCheck(snake_copy)):
#                 options.append(self.getDistance((0,1)))
#                 directionList.append((0,1))
#         if(inverseDir != (0,-1)):
#             snake_copy = moveSnake(snake, (0,-1))
#             if(not collisionCheck(snake_copy)):
#                 options.append(self.getDistance((0,-1)))
#                 directionList.append((0,-1))
#         if(inverseDir != (1,0)):
#             snake_copy = moveSnake(snake, (1,0))
#             if(not collisionCheck(snake_copy)):
#                 options.append(self.getDistance((1,0)))
#                 directionList.append((1,0))
#         if(inverseDir != (-1,0)):
#             snake_copy = moveSnake(snake, (-1,0))
#             if(not collisionCheck(snake_copy)):
#                 options.append(self.getDistance((-1,0)))
#                 directionList.append((-1,0))
#         safeList = []
#         for x in directionList:
#             safeList.append(self.GlobalToLocalDir(x))
#         return safeList


#            # consider right and left  IE
        
#         # min = 99999999999999
#         # for x,y in zip(options, directionList):
#         #     if min> x:
#         #         min = x
#         #         direction = y
#         # if(len(options) == 0):
#         #     return (0,1)
#         # return direction



#     # #
#     # def GetSafeDirections(self, snake_copy): #get the direction
#     #             # returns the future reward of next state
#     #             Q_Table_Right, Q_Table_Left, Q_Table_Straight = 0,0,0
        
#     #             #Get Straight, Right, and Left
#     #             GoLeft = self.LocalToGlobalDir("left")
#     #             GoRight = self.LocalToGlobalDir("right")
#     #             GoStraight = self.LocalToGlobalDir("straight")
        
#     #             #Get Action Values in all 3 directions    
#     #             left = not collisionCheck(moveSnake(snake_copy,GoLeft))
#     #             right = not collisionCheck(moveSnake(snake_copy, GoRight))
#     #             straight = not collisionCheck(moveSnake(snake_copy,GoStraight))
#     #             return left, right, straight
    

#     # rework this function later
#     # return the value of taking an action in state S                                # qpi(s,a)                                                  
#     # (move snake clone and manually check score)
#     #  Action Value (Q):               Q(s,a) = E[R + γV(s')]
#     def GetActionValue(self, snake_copy): #get the direction
#         # returns the future reward of next state
#         Q_Table_Right, Q_Table_Left, Q_Table_Straight = 0,0,0

#                 #Get Straight, Right, and Left
#         GoLeft = self.LocalToGlobalDir("left")
#         GoRight = self.LocalToGlobalDir("right")
#         GoStraight = self.LocalToGlobalDir("straight")

#         #Get Action Values in all 3 directions    
#         Q_Table_Left = self.GetStateValue(moveSnake(snake_copy,GoLeft))
#         Q_Table_Right = self.GetStateValue(moveSnake(snake_copy, GoRight))
#         Q_Table_Straight = self.GetStateValue(moveSnake(snake_copy,GoStraight))

#         return self.__class__.SA_Pair(Q_Table_Left,Q_Table_Right,Q_Table_Straight) 

#         # # what is the value of the move we just took
#         # apple = self.appleHistory[-1] #get current apple location

#         # reward = 0
#         # if hasEaten(snake_copy, apple):    #eats
#         #     reward =  10
#         # elif collisionCheck(snake_copy): #death
#         #     reward = -10

#         # return self.GetStateValue(snake)


#         # value = self.GetStateValue(snake_copy)
#         # # gama = 0.1
#         # # print(reward, "reward")
#         # # print(value, "value")
#         # return reward# + gama*value


    
#     # #does reward after moving snake
#     def GetNextReward(self,snake_copy):
#         apple = self.appleHistory[-1] #get current apple location
        
#         if hasEaten(snake_copy, apple):    #eats
#             return 10
#         elif collisionCheck(snake_copy): #death
#             return -10
#         else:
#             return 0                #doesn't eat or die




#     # retreive reward
#     # retreive future reward                   currVal+ a[r+ ]
#     # Q-Learning Update Equation:     Q(s,a) = Q(s,a) + α[R + γ max Q(s',a') - Q(s,a)]

#     # Reward (R ):                    R(x) = + or - 10 based on distance   --done
#     # State Value (V):                V(s) = max Q(s,a)  --done
#     # Action Value (Q):               Q(s,a) = E[R + γV(s')]      --done
#     # Q-Learning Update Equation:     Q(s,a) = Q(s,a) + α[R + γq(s',a') - Q(s,a)]

#         # select the action
#         # update the reward
#         # then go

    
                                                        

#         #  Q(s,a) = Q(s,a) + α[vpi(s) - Q(s,a)]
#     def getDirection(self):
#         # Guard: return default direction if history is empty (first tick)
#         if not self.snakeHistory or not self.snakeHistory[-1] or not self.directionHistory:
#             raise RuntimeError("getDirection called with empty history in qlearning if goes off remove this line from q learning or investigate")
#             return (0, 1)
        
#         snake = self.snakeHistory[-1]
#         left, right, straight = 0, 0, 0
#         learningRate = 1
#         gama = 0.9

#         R = 0
#         explore = random.randint(0,100)
#         Direction = None

#         # move the snake
#         # calculate reward
#         # add to the q table


#         # reward + future reward
#         StateValue = self.GetStateValue(snake)
#         actionValue = self.GetActionValue(snake) #this is next value
#         state_key = (tuple(snake), tuple(self.appleHistory[-1]), snake[0])

#         #remove deadly directions from the q table by making them -10 so they are not chosen
#         safeMoves = self.GetSafeMoves()


        
#         #Straight Right or Left -- stores direction of largest Q value on q table
#         Local_direction = self.Qtable[state_key].argMax(safeMoves, self) #argmax for direction




#         # move the snake -- explore or exploit 
#         print(explore/100, "explore", EPSILON, "epsilon")
#         if(explore/100 < EPSILON):                              # explore
#             god = random.randint(1,3)
#             counter = 0

#             #this one checks random directions until a safe one is found or has checked all directions
#             def GetRandom(counter=0, choice=None):
#                 R = 0
#                 god = ((choice+counter) % 3)+1
#                 if god == 1:
#                     Direction = self.LocalToGlobalDir("left")
#                 elif god == 2:
#                     Direction = self.LocalToGlobalDir("right")
#                 elif god == 3:
#                     Direction = self.LocalToGlobalDir("straight")
#                 R = self.GetNextReward(moveSnake(snake, Direction)) #move snake in decided direction
#                 #try every other number combo
#                 if R < 0 and counter <= 4:

#                     return GetRandom(counter+1, choice)
#                 return Direction, R
#             print("getting random direction")
#             Direction, R = GetRandom(counter,god)
#         else:                                           #exploit
#             #calculate the reward -- we already know the direction, so one calculation
#             print("getting greedy direction")
#             if(Local_direction == "tie"):                                 #create tie breaker
#                 Direction = super().getDirection()
#                 print("tie breaker")
#             else:
#                 # print("snake cop dir: ", self.LocalToGlobalDir(Local_direction),"unmoved head: ",  self.snakeHistory[-1][0])

#                 # print("non greedy",  self.LocalToGlobalDir(Local_direction), "greedy: ", super().getDirection(), Local_direction)
#                 # print("Qlearn moved loc", self.LocalToGlobalDir(Local_direction),"moved head: ",  moveSnake(snake, self.LocalToGlobalDir(Local_direction))[0], Local_direction)
#                 # print("greedy moved loc", super().getDirection(),"moved head: ",  moveSnake(snake, super().getDirection())[0], self.GlobalToLocalDir(super().getDirection()))
#                 Direction = self.LocalToGlobalDir(Local_direction)        #no tie breaker needed
#                 # Direction = super().getDirection()
# # a
                

#             #calgculate total reward
#             R = self.GetNextReward(moveSnake(snake,Direction))



#         # if R == -10:  # collision ends the episode
#         #     next_value = 0


#         # Local_direction = self.GlobalToLocalDir(Direction)
#         #ai debug print start
#         # if -10 in (
#         #     DeadlyDirections.left,
#         #     DeadlyDirections.right,
#         #     DeadlyDirections.straight,
#         # ) or R < 0:
#         #     q_values = self.Qtable[state_key]
#         #     predicted_head = moveSnake(snake, Direction)[0]
#         #     mode = "explore" if explore < EPSILON else "exploit"
#         #     print(
#         #         "[Q decision]",
#         #         f"head={snake[0]} heading={self.directionHistory[-1]} "
#         #         f"apple={self.appleHistory[-1]}",
#         #         f"immediate=(L:{DeadlyDirections.left},"
#         #         f"R:{DeadlyDirections.right},S:{DeadlyDirections.straight})",
#         #         f"q=(L:{q_values.left},R:{q_values.right},"
#         #         f"S:{q_values.straight})",
#         #         f"mode={mode} chosen={Local_direction}->{Direction} "
#         #         f"predicted_head={predicted_head} reward={R}",
#         #     )
#         #     #ai debug print end
#         Local_direction = self.GlobalToLocalDir(Direction)

#         # Previous update (uncomment to restore the prior Q update):
#         # Qpi = self.GetStateValue(snake)
#         # Vprime = max(actionValue.left, actionValue.right, actionValue.straight)
#         # Qpi = Qpi + learningRate * (R + gama * Vprime - Qpi)
#         # LearningStep = self.Qtable[state_key]
#         # if Local_direction == "right":
#         #     LearningStep.right = Qpi
#         # elif Local_direction == "left":
#         #     LearningStep.left = Qpi
#         # elif Local_direction == "straight":
#         #     LearningStep.straight = Qpi
#         # self.Qtable[state_key] = LearningStep


#         actionValue = self.GetActionValue(snake) #this is next value
#         Qpi = self.Qtable[state_key]#self.GetStateValue(snake)  #returns value of state in chosen direction (left right straight)
#                 # Vprime = max(actionValue.left, actionValue.right, actionValue.straight) # takes max action value
        

#         #update the Qtable in direction chosen
#         # LearningStep = self.Qtable[state_key]
#         if Local_direction == "right":
#             self.Qtable[state_key].right = Qpi.right + learningRate * (R + gama * actionValue.right - Qpi.right)
#         elif Local_direction == "left":
#             self.Qtable[state_key].left = Qpi.left + learningRate * (R + gama * actionValue.left - Qpi.left)
#         elif Local_direction == "straight":
#             self.Qtable[state_key].straight = Qpi.straight+ learningRate * (R + gama * actionValue.straight - Qpi.straight)
        



#         # Local_direction = self.GlobalToLocalDir(Direction)
#         # # LearningStep = self.Qtable[state_key]
#         # if Local_direction == "right": 
#         #     self.Qtable[state_key].right = self.Qtable[state_key].right + learningRate * (R + gama * actionValue.right - self.Qtable[state_key].right)
#         # elif Local_direction == "left":
#         #     self.Qtable[state_key].left = self.Qtable[state_key].left + learningRate * (R + gama * actionValue.left - self.Qtable[state_key].left)

#         # elif Local_direction == "straight":

#         #     self.Qtable[state_key].straight = self.Qtable[state_key].straight + learningRate * (R + gama * actionValue.straight - self.Qtable[state_key].straight)

#         # else:
#         #     raise RuntimeError("there is a major error on get direction in Qlearning", Local_direction)

#         # if R < 0:
#         #     next_q = 0
        
# # 10000
#         # # updated_q = 
#         # if Local_direction == "right":
            
#         # elif Local_direction == "left":
#         # elif Local_direction == "straight":
#         # else:
#         #     raise RuntimeError("there is a major error on get direction in Qlearning", Local_direction)
 
#         return Direction


        

        
        
#         # this has no directin safety so it can drive it into a wall. OOOPS 
#         # QL will fix it? I hope
 
            



        

#         # Q(S_t, A_t) ← Q(S_t, A_t) + α[R_(t+1) + γ max_a (Q(S_(t+1), a) - Q(S_t, A_t))]


#         # pass


#     def gameOver(self):
#         # Add any end-of-game updates here (optional)
#         super().gameOver()  # Keeps parent's score logging and resetPlayer()
#         pass

class Qlearning(player):

    # Reward (R ):                    R(x) = + or - 10 based on distance   --done
    # State Value (V):                V(s) = max Q(s,a)  --done
    # Action Value (Q):               Q(s,a) = E[R + γV(s')]      --done
    # Q-Learning Update Equation:     Q(s,a) = Q(s,a) + α[R + γ  V(s) - Q(s,a)]


    def __init__(self, agentType=None, averageScore=0, name=None):
        super().__init__(agentType="Qlearning", averageScore=averageScore, name=name)
        self.type = "Qlearning"
        # Add any custom attributes you need here (e.g., tables, hyperparameters)            

        # NEW KEY PAIR CODE: dictionary_capitals['State'] = 'SA pair'
        self.Qtable = {} #makes a dictionary to store the q values
        self.Qtabble_headPos = {} #makes a dictionary to store the q values
        self.Qtable_headToTailDistance = {} #makes a dictionary to store the q values
        self.Qtable_applePos = {} #makes a dictionary to store the q values
        self.Qtable_snakePos = {} #makes a dictionary to store the q values
        # modified to work with q table

    def addStats(self, snake, apple, stepCount, score, direction):
        # super().addStats(snake, apple, stepCount, score, direction)
        super().addStats(snake, apple, stepCount, score, direction)




            #data structure that stores values needed
    class SA_Pair:
            
        def __init__(self, left,right,straight):
            #Values of actions 
            self.left = left
            self.right = right
            self.straight = straight

    


            
        def argMax(self,safeMoves, selfClass):
            safe_directions = [
                direction
                for direction in ("left", "right", "straight")
                if direction in safeMoves
            ]
            if not safe_directions:
                print("no safe moves")
                return "straight" 
            max_value = max(getattr(self, direction) for direction in safe_directions)
            best_directions = [
                direction
                for direction in safe_directions
                if getattr(self, direction) == max_value
            ]
            if len(best_directions) > 1:
                print("is a tie")
            return random.choice(best_directions)

    
            
        # def argMax(self,safeMoves, selfClass):

        #     if len(safeMoves) == 0:
        #         print("no safe moves")
        #         # return selfClass.GlobalToLocalDir(super(Qlearning, selfClass).getDirection())
        #         return "straight" 

            
        #     if self.left > self.right and self.left > self.straight and "left" in safeMoves:
        #         print("not tie", self.left, "left", self.right, "right", self.straight, "straight")
        #         # print("left: ", leftSafe, "right: ", rightSafe, "straight: ", straightSafe)
        #         # return selfClass.GlobalToLocalDir(super(Qlearning, selfClass).getDirection())
        #         return "left"
        #     elif self.right > self.left and self.right > self.straight and "right" in safeMoves:
        #         print("not tie ", self.right, "right", self.left, "left", self.straight, "straight")
        #         # print("left: ", leftSafe, "right: ", rightSafe, "straight: ", straightSafe)
        #         # return selfClass.GlobalToLocalDir(super(Qlearning, selfClass).getDirection())
        #         return "right"
        #     elif self.straight > self.left and self.straight > self.right and "straight" in safeMoves:
        #         print("not tie ", self.straight, "straight", self.left, "left", self.right, "right")
        #         # print("left: ", leftSafe, "right: ", rightSafe, "straight: ", straightSafe)
        #         # return selfClass.GlobalToLocalDir(super(Qlearning, selfClass).getDirection())
        #         return "straight"
        #     else:

        #         max_value = max(self.left, self.right, self.straight)
        #         tied_directions = []
        #         print("is a tie")

        #         if self.left == max_value and "left" in safeMoves:
        #             tied_directions.append("left")
        #         if self.right == max_value and "right" in safeMoves:
        #             tied_directions.append("right")
        #         if self.straight == max_value and "straight" in safeMoves:
        #             tied_directions.append("straight")
        #                 # Handle ties
        #                 #                 
        #         if(self.straight == -10):
        #             print(self.straight, "straight")
        #             print(self.left, "left")
        #             print(self.right, "right")
        #             print(tied_directions)
        #             print("\n")
        #         if(len(tied_directions) == 0):
        #             print("no safe directions")
        #             # return selfClass.GlobalToLocalDir(super(Qlearning, selfClass).getDirection())
        #             return "straight"
        #         else:
        #             # return selfClass.GlobalToLocalDir(super(Qlearning, selfClass).getDirection())
        #             return random.choice(tied_directions)                                                             

    #for AI, a potential bug in the future = 2 state look ahead with new apple returns old apple location unless i patch key function
    def getKey(self, snake):
        return (tuple(snake), tuple(self.appleHistory[-1]), snake[0])
    
    # tells the agent if direction is left right or straight
    def GlobalToLocalDir(self, newDirection):
        if not self.directionHistory:
            return "straight"

        if(newDirection != (0,1) and newDirection != (0,-1) and newDirection != (1,0) and newDirection != (-1,0)):
            raise ValueError("newDirection must be a valid direction tuple")
        cur = self.directionHistory[-1]
        if cur == newDirection:
            return "straight"
        if cur == (0,1):
            if newDirection == (1,0):
                return "right"
            elif newDirection == (-1,0):
                return "left"
        elif cur == (0,-1):
            if newDirection == (-1, 0):
                return "right"
            elif newDirection == (1,0):
                return "left"
        elif cur == (1,0):
            if newDirection == (0, -1):
                return "right"
            elif newDirection == (0, 1):
                return "left"
        elif cur == (-1,0):
            if newDirection == (0, 1):
                return "right"
            elif newDirection == (0, -1):
                return "left"
        print("going straight debug statement")
        return "straight"

    # local to global direction -- for future make params always local direction
    def LocalToGlobalDir(self, newDirection):
        cur = self.directionHistory[-1]
        if "straight" == newDirection:
            return cur
        if(newDirection != "left" and newDirection != "right"):
            raise ValueError("newDirection must be 'left' or 'right'")
        if cur == (0,1):
            if newDirection == "right":
                return (1,0)
            elif newDirection == "left":
                return (-1,0)
        elif cur == (0,-1):
            if newDirection == "right":
                return (-1, 0)
            elif newDirection == "left":
                return (1,0)
        elif cur == (1,0):
            if newDirection == "right":
                return (0, -1)
            elif newDirection == "left":
                return (0, 1)
        elif cur == (-1,0):
            if newDirection == "right":
                return (0, 1)
            elif newDirection == "left":
                return (0, -1)
        return cur


    # value of current state not needed i think. V(s) = max Q(s,a)
    def GetStateValue(self, snake, Local_direction = None):#--done
        # self.getKey(snake)
        Q_value = self.Qtable.get((tuple(snake), tuple(self.appleHistory[-1]), snake[0]))

        #if it is a new state, (None) and populate Q table
        if(Q_value == None):
            self.Qtable[(tuple(snake), tuple(self.appleHistory[-1]), snake[0])] =  self.__class__.SA_Pair(0,0,0)
            Q_value = self.Qtable.get((tuple(snake), tuple(self.appleHistory[-1]), snake[0])) #

        if Local_direction == None:
            #get the Q value 
                #return the max value 
            return max(Q_value.right, Q_value.left, Q_value.straight) 
        elif Local_direction == "right":
            return self.Qtable.get((tuple(snake), tuple(self.appleHistory[-1]), snake[0])).right
        elif Local_direction == "left":
            return self.Qtable.get((tuple(snake), tuple(self.appleHistory[-1]), snake[0])).left
        elif Local_direction == "straight":
            return self.Qtable.get((tuple(snake), tuple(self.appleHistory[-1]), snake[0])).straight


        # might be a bug on the returnof the function here

    
    #modified getDirection from super complex but works 100% of the time and lacks bug
    def GetSafeMoves(self):
        # if(len(self.directionHistory) == 0):
        #     return (0,1)
        if not self.snakeHistory or not self.snakeHistory[-1]:
            return (0, 1)

        snake = self.snakeHistory[-1]
        direction = self.directionHistory[-1]
        inverseDir = (direction[0]*-1,direction[1]*-1)
        options = []
        InverseCase = True


        directionList = []#[(0,1), (0,-1), (1,0), (-1,0)]
        if(inverseDir != (0,1)):
            snake_copy = moveSnake(snake, (0,1))
            if(not collisionCheck(snake_copy)):
                options.append(self.getDistance((0,1)))
                directionList.append((0,1))
        if(inverseDir != (0,-1)):
            snake_copy = moveSnake(snake, (0,-1))
            if(not collisionCheck(snake_copy)):
                options.append(self.getDistance((0,-1)))
                directionList.append((0,-1))
        if(inverseDir != (1,0)):
            snake_copy = moveSnake(snake, (1,0))
            if(not collisionCheck(snake_copy)):
                options.append(self.getDistance((1,0)))
                directionList.append((1,0))
        if(inverseDir != (-1,0)):
            snake_copy = moveSnake(snake, (-1,0))
            if(not collisionCheck(snake_copy)):
                options.append(self.getDistance((-1,0)))
                directionList.append((-1,0))
        safeList = []
        for x in directionList:
            safeList.append(self.GlobalToLocalDir(x))
        return safeList


           # consider right and left  IE
        
        # min = 99999999999999
        # for x,y in zip(options, directionList):
        #     if min> x:
        #         min = x
        #         direction = y
        # if(len(options) == 0):
        #     return (0,1)
        # return direction

    def explore(self, snake):
            god = random.randint(1,3)
            print("exploring")
            counter = 0

            #this one checks random directions until a safe one is found or has checked all directions
            def GetRandom(counter=0, choice=None):
                R = 0
                god = ((choice+counter) % 3)+1
                if god == 1:
                    Direction = self.LocalToGlobalDir("left")
                elif god == 2:
                    Direction = self.LocalToGlobalDir("right")
                elif god == 3:
                    Direction = self.LocalToGlobalDir("straight")
                R = self.GetNextReward(moveSnake(snake, Direction)) #move snake in decided direction
                #try every other number combo
                if R < 0 and counter <= 4:

                    return GetRandom(counter+1, choice)
                return Direction, R
            # print("getting random direction")
            Direction, R = GetRandom(counter,god)
            return Direction, R



    # rework this function later
    # return the value of taking an action in state S                                # qpi(s,a)                                                  
    # (move snake clone and manually check score)
    #  Action Value (Q):               Q(s,a) = E[R + γV(s')]
    def GetActionValue(self, snake_copy): #get the direction
        # returns the future reward of next state
        Q_Table_Right, Q_Table_Left, Q_Table_Straight = 0,0,0

        #Get Straight, Right, and Left
        GoLeft = self.LocalToGlobalDir("left")
        GoRight = self.LocalToGlobalDir("right")
        GoStraight = self.LocalToGlobalDir("straight")

        #Get Action Values in all 3 directions    
        Q_Table_Left = self.GetStateValue(moveSnake(snake_copy,GoLeft))
        Q_Table_Right = self.GetStateValue(moveSnake(snake_copy, GoRight))
        Q_Table_Straight = self.GetStateValue(moveSnake(snake_copy,GoStraight))

        return self.__class__.SA_Pair(Q_Table_Left,Q_Table_Right,Q_Table_Straight) 

        # # what is the value of the move we just took
        # apple = self.appleHistory[-1] #get current apple location

        # reward = 0
        # if hasEaten(snake_copy, apple):    #eats
        #     reward =  10
        # elif collisionCheck(snake_copy): #death
        #     reward = -10

        # return self.GetStateValue(snake)


        # value = self.GetStateValue(snake_copy)
        # # gama = 0.1
        # # print(reward, "reward")
        # # print(value, "value")
        # return reward# + gama*value

    # #does reward after moving snake
    def GetNextReward(self,snake_copy):
        apple = self.appleHistory[-1] #get current apple location
        
        if hasEaten(snake_copy, apple):    #eats
            return 10
        elif collisionCheck(snake_copy): #death
            return -10
        else:
            return 0                #doesn't eat or die

                   

        #  Q(s,a) = Q(s,a) + α[vpi(s) - Q(s,a)]
    
    def getDirection(self):
        #taask list:
        # 1. simplify the living shit out fo this algroithm
        # 2. add a second q table to make it double q learning

        # move the snake
        # calculate reward
        # add to the q table

        
        # Guard: return default direction if history is empty (first tick)
        if not self.snakeHistory or not self.snakeHistory[-1] or not self.directionHistory:
            raise RuntimeError("getDirection called with empty history in qlearning if goes off remove this line from q learning or investigate")
            return (0, 1)
        
        #set params needed
        R = 0
        snake = self.snakeHistory[-1]                                          #this stores the 
        state_key = (tuple(snake), tuple(self.appleHistory[-1]), snake[0])

        

        # Get action and Q values 
        # Qpi = Qpi + learningRate * (R + gama * Vprime - Qpi)
        self.GetStateValue(snake)  ##populate q table + returns value of state in chosen direction (left right straight)



        #("Left", "Right", "straight") -- stores direction of largest Q value on q table
        Local_direction = self.Qtable[state_key].argMax(self.GetSafeMoves(), self) #("Left", "Right", "straight") -- argmax for direction
        Direction = None                                                           # ordered pair or (x,y)        -- stores snake direction



        # move the snake -- explore or exploit returns direction chosen
        explore = random.randint(0,100)/100                     
        if(explore < EPSILON):                              # explore
            #get exploratory direction + new reward
            Direction, R = self.explore(snake)
        else:                                               #exploit
            if(Local_direction == "tie"):                                     #create tie breaker
                Direction = super().getDirection()
            else:
                Direction = self.LocalToGlobalDir(Local_direction)        #no tie breaker needed

            #calgculate total reward
            R = self.GetNextReward(moveSnake(snake,Direction))

        # Local_direction -> (left right or straight) (for next move)
        Local_direction = self.GlobalToLocalDir(Direction)

                # Qpi = Qpi + learningRate * (R + gama * Vprime - Qpi)
        actionValue = self.GetActionValue(snake) #this is next value
        Qpi = self.GetStateValue(snake, Local_direction)  ##populate q table + returns value of state in chosen direction (left right straight)



        #update the Qtable in direction chosen
        # LearningStep = self.Qtable[state_key]
        if Local_direction == "right":
            self.Qtable[state_key].right = Qpi + 1 * (R + GAMMA * actionValue.right - Qpi)
        elif Local_direction == "left":
            self.Qtable[state_key].left = Qpi + 1 * (R + GAMMA * actionValue.left - Qpi)
        elif Local_direction == "straight":
            self.Qtable[state_key].straight = Qpi+ 1 * (R + GAMMA * actionValue.straight - Qpi)

        return Direction

        


    def gameOver(self):
        # Add any end-of-game updates here (optional)
        super().gameOver()  # Keeps parent's score logging and resetPlayer()
        pass









# # # # #this is q learnign, but instead of 1 key per state, i do 2+ keys per state
class DoubleQlearning(player):

    # Reward (R ):                    R(x) = + or - 10 based on distance   --done
    # State Value (V):                V(s) = max Q(s,a)  --done
    # Action Value (Q):               Q(s,a) = E[R + γV(s')]      --done
    # Q-Learning Update Equation:     Q(s,a) = Q(s,a) + α[R + γ  V(s) - Q(s,a)]


    def __init__(self, agentType=None, averageScore=0, name=None):
        super().__init__(agentType="Qlearning", averageScore=averageScore, name=name)
        self.type = "DoubleQlearning"
        # Add any custom attributes you need here (e.g., tables, hyperparameters)            

        # NEW KEY PAIR CODE: dictionary_capitals['State'] = 'SA pair'
        self.Qtable = {} #makes a dictionary to store the q values
        self.Qtabble_headPos = {} #makes a dictionary to store the q values
        self.Qtable_headToTailDistance = {} #makes a dictionary to store the q values
        self.Qtable_applePos = {} #makes a dictionary to store the q values
        self.Qtable_snakePos = {} #makes a dictionary to store the q values
        self.HeadToTailDistance = []  #stores distance between head and tail of the snake 
        # modified to work with q table
        
        self.keyList = [] #this will store the key for all of the huristics on one key table rather than many
        self.huristicWeightList = [] # stores the weight of each huristic in the reward function
        self.weightUpdate = False
        self.weightUpdateGameTotal = 10
        self.weightUpdateCounter = 0
        self.currentWeightScoreAvg = 0
        self.canidateWeightScoreAvg = 0
        self.weightsTested = 0



    def GetHeadToTailDistance(self,snake):      
        head = snake[0]
        tail = snake[-1]
        # snake = (snake[0]+direction[0], snake[1]+direction[1])
        # return abs(abs(snake[0]-apple[0])**2 + abs(snake[1]-apple[1])**2)
        if self.norm == "L1":
            return abs(abs(head[0] - tail[0]) +  abs(head[1] - tail[1]))
        elif self.norm == "L2":
            return abs(abs(head[0]-tail[0])**2 + abs(head[1]-tail[1])**2)
        else:
            return max(abs(head[0] - tail[0]), abs(head[1] - tail[1]))

    #added head to tail distance    
    def addStats(self, snake, apple, stepCount, score, direction):
        # super().addStats(snake, apple, stepCount, score, direction)
        super().addStats(snake, apple, stepCount, score, direction)
        self.HeadToTailDistance.append(self.GetHeadToTailDistance(snake))




            #data structure that stores values needed
    class SA_Pair:
            
        def __init__(self, left,right,straight):
            #Values of actions 
            self.left = left
            self.right = right
            self.straight = straight

    


            

    
            
        # def argMax(self,safeMoves, selfClass):

        #     if len(safeMoves) == 0:
        #         print("no safe moves")
        #         # return selfClass.GlobalToLocalDir(super(Qlearning, selfClass).getDirection())
        #         return "straight" 

            
        #     if self.left > self.right and self.left > self.straight and "left" in safeMoves:
        #         print("not tie", self.left, "left", self.right, "right", self.straight, "straight")
        #         # print("left: ", leftSafe, "right: ", rightSafe, "straight: ", straightSafe)
        #         # return selfClass.GlobalToLocalDir(super(Qlearning, selfClass).getDirection())
        #         return "left"
        #     elif self.right > self.left and self.right > self.straight and "right" in safeMoves:
        #         print("not tie ", self.right, "right", self.left, "left", self.straight, "straight")
        #         # print("left: ", leftSafe, "right: ", rightSafe, "straight: ", straightSafe)
        #         # return selfClass.GlobalToLocalDir(super(Qlearning, selfClass).getDirection())
        #         return "right"
        #     elif self.straight > self.left and self.straight > self.right and "straight" in safeMoves:
        #         print("not tie ", self.straight, "straight", self.left, "left", self.right, "right")
        #         # print("left: ", leftSafe, "right: ", rightSafe, "straight: ", straightSafe)
        #         # return selfClass.GlobalToLocalDir(super(Qlearning, selfClass).getDirection())
        #         return "straight"
        #     else:

        #         max_value = max(self.left, self.right, self.straight)
        #         tied_directions = []
        #         print("is a tie")

        #         if self.left == max_value and "left" in safeMoves:
        #             tied_directions.append("left")
        #         if self.right == max_value and "right" in safeMoves:
        #             tied_directions.append("right")
        #         if self.straight == max_value and "straight" in safeMoves:
        #             tied_directions.append("straight")
        #                 # Handle ties
        #                 #                 
        #         if(self.straight == -10):
        #             print(self.straight, "straight")
        #             print(self.left, "left")
        #             print(self.right, "right")
        #             print(tied_directions)
        #             print("\n")
        #         if(len(tied_directions) == 0):
        #             print("no safe directions")
        #             # return selfClass.GlobalToLocalDir(super(Qlearning, selfClass).getDirection())
        #             return "straight"
        #         else:
        #             # return selfClass.GlobalToLocalDir(super(Qlearning, selfClass).getDirection())
        #             return random.choice(tied_directions)


        def argMaxList(self, safeMoves):

            # 1.  get safe directions
            # 2.  get the max
            # 3.  get ties

            # MODS NEEDED TO WORK FOR NEW CASE
            # 1. do this exact thing but return a maxValue list of all of the keys on the Keylist and then deal with the weighting but maybe do it in a different function tbh. 
 
            # get safe directions 
            safe_directions = []
            if "left" in safeMoves:
                safe_directions.append("left")
            if "right" in safeMoves:
                safe_directions.append("right")
            if "straight" in safeMoves:
                safe_directions.append("straight")

            if not safe_directions:
                print("no safe moves")
                return "straight"

            max_value_list = []
            direction_list = []


            # make sure the weights are populated with values 
            if len(self.huristicWeightList) == 0:
                for i in range(len(self.keyList)):
                    self.huristicWeightList.append(1/len(self.keyList))#make every huristic weighted evenly at start

                
            # make sa pair to store direction total
            Q_total = self.__class__.SA_Pair(0,0,0)


            # get the weighted total for each direction
            for w, key, in zip(self.huristicWeightList, self.keyList):
                Q_value  = self.Qtable.get(key)
                Q_total.right = Q_total.right + Q_value.right * w
                Q_total.left  = Q_total.left  + Q_value.left  * w
                Q_total.straight  = Q_total.straight  + Q_value.straight  * w



            
            # for key in self.keyList:
            max_value = float("-inf")
            # Q_value  = self.Qtable.get(key)

            # collect the max direction
            # check scores of all directions 
            for direction in safe_directions:
                if direction == "left":
                    if Q_total.left > max_value:
                        max_value = Q_total.left
                elif direction == "right":
                    if Q_total.right > max_value:
                        max_value = Q_total.right
                elif direction == "straight":
                    if Q_total.straight > max_value:
                        max_value = Q_total.straight
                    




                
            # the max function can't work here since we need to eliminate directions
            best_directions = []
        
            # find ties in direction
            for direction in safe_directions:
                    if direction == "left" and Q_total.left == max_value:
                        best_directions.append("left")
                    elif direction == "right" and Q_total.right == max_value:
                        best_directions.append("right")
                    elif direction == "straight" and Q_total.straight == max_value:
                        best_directions.append("straight")


                # append the max value and best direction to return for later
                # direction_list.append(best_directions)
                # max_value_list.append(max_value)
            # direction_list, max_value_list #
            return random.choice(best_directions) #returns the random selection of the best direction
                                                             


    # tells the agent if direction is left right or straight
    def GlobalToLocalDir(self, newDirection):
        if not self.directionHistory:
            return "straight"

        if(newDirection != (0,1) and newDirection != (0,-1) and newDirection != (1,0) and newDirection != (-1,0)):
            raise ValueError("newDirection must be a valid direction tuple")
        cur = self.directionHistory[-1]
        if cur == newDirection:
            return "straight"
        if cur == (0,1):
            if newDirection == (1,0):
                return "right"
            elif newDirection == (-1,0):
                return "left"
        elif cur == (0,-1):
            if newDirection == (-1, 0):
                return "right"
            elif newDirection == (1,0):
                return "left"
        elif cur == (1,0):
            if newDirection == (0, -1):
                return "right"
            elif newDirection == (0, 1):
                return "left"
        elif cur == (-1,0):
            if newDirection == (0, 1):
                return "right"
            elif newDirection == (0, -1):
                return "left"
        print("going straight debug statement")
        return "straight"

    # local to global direction -- for future make params always local direction
    def LocalToGlobalDir(self, newDirection):
        cur = self.directionHistory[-1]
        if "straight" == newDirection:
            return cur
        if(newDirection != "left" and newDirection != "right"):
            raise ValueError("newDirection must be 'left' or 'right'")
        if cur == (0,1):
            if newDirection == "right":
                return (1,0)
            elif newDirection == "left":
                return (-1,0)
        elif cur == (0,-1):
            if newDirection == "right":
                return (-1, 0)
            elif newDirection == "left":
                return (1,0)
        elif cur == (1,0):
            if newDirection == "right":
                return (0, -1)
            elif newDirection == "left":
                return (0, 1)
        elif cur == (-1,0):
            if newDirection == "right":
                return (0, 1)
            elif newDirection == "left":
                return (0, -1)
        return cur


    # value of current state not needed i think. V(s) = max Q(s,a)
    def GetStateValue(self, snake, Local_direction = None):#--done
        # self.getKey(snake)
        Q_value_list = []

        for key in self.keyList:
            Q_value = self.Qtable.get(key)

            #if it is a new state, (None) and populate Q table
            if(Q_value == None):
                self.Qtable[key] =  self.__class__.SA_Pair(0,0,0)
                Q_value = self.Qtable.get(key) #
            Q_value_list.append(max(Q_value.right, Q_value.left, Q_value.straight))

        return Q_value_list

        # if Local_direction == None:
            #get the Q value 
                #return the max value 
        
            # return #, max(Q_ValueheadToTailDistance.left, Q_ValueheadToTailDistance.right,Q_ValueheadToTailDistance.straight) 
        # elif Local_direction == "right":
        #     return self.Qtable.get((tuple(snake), tuple(self.appleHistory[-1]), snake[0])).right, self.Qtable_headToTailDistance.get((self.GetHeadToTailDistance(snake), self.scoreHistory[-1])).right
        # elif Local_direction == "left":
        #     return self.Qtable.get((tuple(snake), tuple(self.appleHistory[-1]), snake[0])).left, self.Qtable_headToTailDistance.get((self.GetHeadToTailDistance(snake), self.scoreHistory[-1])).left
        # elif Local_direction == "straight":
        #     return self.Qtable.get((tuple(snake), tuple(self.appleHistory[-1]), snake[0])).straight, self.Qtable_headToTailDistance.get((self.GetHeadToTailDistance(snake), self.scoreHistory[-1])).straight


        # might be a bug on the returnof the function here

    
    #modified getDirection from super complex but works 100% of the time and lacks bug
    def GetSafeMoves(self):
        # if(len(self.directionHistory) == 0):
        #     return (0,1)
        if not self.snakeHistory or not self.snakeHistory[-1]:
            return (0, 1)

        snake = self.snakeHistory[-1]
        direction = self.directionHistory[-1]
        inverseDir = (direction[0]*-1,direction[1]*-1)
        options = []
        InverseCase = True


        directionList = []#[(0,1), (0,-1), (1,0), (-1,0)]
        if(inverseDir != (0,1)):
            snake_copy = moveSnake(snake, (0,1))
            if(not collisionCheck(snake_copy)):
                options.append(self.getDistance((0,1)))
                directionList.append((0,1))
        if(inverseDir != (0,-1)):
            snake_copy = moveSnake(snake, (0,-1))
            if(not collisionCheck(snake_copy)):
                options.append(self.getDistance((0,-1)))
                directionList.append((0,-1))
        if(inverseDir != (1,0)):
            snake_copy = moveSnake(snake, (1,0))
            if(not collisionCheck(snake_copy)):
                options.append(self.getDistance((1,0)))
                directionList.append((1,0))
        if(inverseDir != (-1,0)):
            snake_copy = moveSnake(snake, (-1,0))
            if(not collisionCheck(snake_copy)):
                options.append(self.getDistance((-1,0)))
                directionList.append((-1,0))
        safeList = []
        for x in directionList:
            safeList.append(self.GlobalToLocalDir(x))
        return safeList


           # consider right and left  IE
        
        # min = 99999999999999
        # for x,y in zip(options, directionList):
        #     if min> x:
        #         min = x
        #         direction = y
        # if(len(options) == 0):
        #     return (0,1)
        # return direction

    def explore(self, snake):
            god = random.randint(1,3)
            print("exploring")
            counter = 0

            #this one checks random directions until a safe one is found or has checked all directions
            def GetRandom(counter=0, choice=None):
                R = 0
                god = ((choice+counter) % 3)+1
                if god == 1:
                    Direction = self.LocalToGlobalDir("left")
                elif god == 2:
                    Direction = self.LocalToGlobalDir("right")
                elif god == 3:
                    Direction = self.LocalToGlobalDir("straight")
                R = self.GetNextReward(moveSnake(snake, Direction)) #move snake in decided direction
                #try every other number combo
                if R < 0 and counter <= 4:

                    return GetRandom(counter+1, choice)
                return Direction, R
            # print("getting random direction")
            Direction, R = GetRandom(counter,god)
            return Direction, R



    # rework this function later
    # return the value of taking an action in state S                                # qpi(s,a)                                                  
    # (move snake clone and manually check score)
    #  Action Value (Q):               Q(s,a) = E[R + γV(s')]
    def GetActionValue(self, snake_copy): #get the direction
        # returns the future reward of next state
        Q_Table_Right, Q_Table_Left, Q_Table_Straight = 0,0,0

        #Get Straight, Right, and Left
        GoLeft = self.LocalToGlobalDir("left")
        GoRight = self.LocalToGlobalDir("right")
        GoStraight = self.LocalToGlobalDir("straight")



        #Get Action Values in all 3 directions    
        Q_Table_Left = self.GetStateValue(moveSnake(snake_copy,GoLeft))
        Q_Table_Right = self.GetStateValue(moveSnake(snake_copy, GoRight))
        Q_Table_Straight = self.GetStateValue(moveSnake(snake_copy,GoStraight))


        ActionValueList = []  #store all fo the action values in a list

        for qValue in range(len(Q_Table_Straight)):
            ActionValueList.append(self.__class__.SA_Pair(Q_Table_Left,Q_Table_Right,Q_Table_Straight))
        return ActionValueList

        # # what is the value of the move we just took
        # apple = self.appleHistory[-1] #get current apple location

        # reward = 0
        # if hasEaten(snake_copy, apple):    #eats
        #     reward =  10
        # elif collisionCheck(snake_copy): #death
        #     reward = -10

        # return self.GetStateValue(snake)


        # value = self.GetStateValue(snake_copy)
        # # gama = 0.1
        # # print(reward, "reward")
        # # print(value, "value")
        # return reward# + gama*value

    # #does reward after moving snake
    def GetNextReward(self,snake_copy):
        apple = self.appleHistory[-1] #get current apple location
        
        if hasEaten(snake_copy, apple):    #eats
            return 10
        elif collisionCheck(snake_copy): #death
            return -10
        else:
            return 0                #doesn't eat or die

                   

        #  Q(s,a) = Q(s,a) + α[vpi(s) - Q(s,a)]
    


    # New algorithm plan:
        # 1. make it so that the huristic is put on a huristicList and then keyed acordeingly. 
        # 2. after htat , what you need to do is add huristicKeyList to the getStateValue funciton
        # 3. lastly, what is fix the update rule
                # goal: 1 table many keys :) -> much simpler code. 
        # 4. make a load balancer function using the baysian approach. 


    #get all keys for this time step
    def GetKeyList(self, snake):
        self.keyList.clear() #remove old keys
        self.keyList.append(tuple(snake), tuple(self.appleHistory[-1]), snake[0])        #snake body position
        self.keyList.append((self.GetHeadToTailDistance(snake), self.scoreHistory[-1]))  #head to tail distance

    def updateWeights(self):
        #impliment later. 
        pass

    # def score_weights(weights, train_seeds, test_seeds):
    #     agent = make_agent(weights=weights)  # fresh Q-tables/agent each trial

    #     for seed in train_seeds:
    #         train_one_episode(agent, seed)

    #     # Measure performance after training; don't learn during evaluation.
    #     scores = [
    #         play_one_episode(agent, seed, learn=False)
    #         for seed in test_seeds
    #     ]
    #     return sum(scores) / len(scores)



    # version 3
    def getDirection(self):
        #task list:
        # 1. simplify the living shit out fo this algroithm
        # 2. add a second q table to make it double q learning
        # if(self.stepCount == 0):
        #     print(" ")

        # Guard: return default direction if history is empty (first tick)
        if not self.snakeHistory or not self.snakeHistory[-1] or not self.directionHistory:
            raise RuntimeError("getDirection called with empty history in qlearning if goes off remove this line from q learning or investigate")
            return (0, 1)


        # self.weightUpdate = False
        # self.weightUpdateGameTotal = 10
        # self.weightUpdateCounter = 0




    
        #set params needed
        R = 0
        snake = self.snakeHistory[-1]                                          #this stores the 
        self.keyList = self.GetKeyList(snake) #(tuple(snake), tuple(self.appleHistory[-1]), snake[0])



        self.GetStateValue(snake)  ##populate q table + returns value of state in chosen direction (left right or straight)

        Direction_list = []      
        Local_direction_list = []                                                     # ordered pair or (x,y)        -- stores snake direction


        #initialize weigths to all the same value summing to 1 for first itteration
        if len(self.huristicWeightList) == 0:
            for i in range(len(self.keyList)):
                self.huristicWeightList.append(1/len(self.keyList))#make every huristic weighted evenly at start


        if(self.gameTotal %100 == 0 and self.gameTotal != 0 or self.weightUdate):
            self.weightUpdateCounter = True
            self.currentWeightScoreAvg = 0
            self.canidateWeightScoreAvg = 0
            
            # it is the first move of the game so set the weights
            if len((self.snakeHistory)) == 1 and self.weightUdateCounter == 0:
                self.updateWeights()
                print("first move of game")

            



        #stores the argmax for each direction by huristic
        # Local_direction_list, argMaxList = self.argMaxList(self.GetSafeMoves())
        Direction = self.argMaxList(self.GetSafeMoves())


        # 1. Importing modules and loading the dataset



        # argmaxLeft = -1000 

        # find the weighting of the argmax
        # for state_key in self.keyList:
        #     argmax = 



        # Local_directionList = self.Qtable[state_key].argMax(self.GetSafeMoves()) #("Left", "Right", "straight") -- argmax for direction
        # Local_direction_ht = self.Qtable_headToTailDistance[(self.GetHeadToTailDistance(snake), self.scoreHistory[-1])].argMax(self.GetSafeMoves(), self) #("Left", "Right", "straight") -- argmax for direction


        # move the snake -- explore or exploit returns direction chosen
        explore = random.randint(0,100)/100                     
        if(explore < EPSILON):                              # explore
            #get exploratory direction + new reward
            Direction, R = self.explore(snake)
        else:                                               #exploit
            for Local_direction in Local_direction_list:
                if(Local_direction == "tie"):                                     #create tie breaker
                    Direction = super().getDirection()
                else:
                    Direction = self.LocalToGlobalDir(Local_direction)        #no tie breaker needed
                # direction_list.append()

            # weight the move funcition here

            #calgculate total reward
            R = self.GetNextReward(moveSnake(snake,Direction))

            # Local_direction -> (left right or straight) (for next move)
            Local_direction = self.GlobalToLocalDir(Direction)



        #choose to update weights or the epochs
        if not self.weightUpdate:
            # Get action and Q values 
            # Qpi = Qpi + learningRate * (R + gama * Vprime - Qpi)
            actionValueList = self.GetActionValue(snake) #this is next value
            QpiList = self.GetStateValue(snake)

            #update the Qtable in direction chosen
            # LearningStep = self.Qtable[state_key]
            # learning step key update
            for actionValue, Qpi, state_key in zip(actionValueList, QpiList, self.keyList):
                if Local_direction == "right":
                    self.Qtable[state_key].right = Qpi + 1 * (R + GAMMA * actionValue.right - Qpi)
                elif Local_direction == "left":
                    self.Qtable[state_key].left = Qpi + 1 * (R + GAMMA * actionValue.left - Qpi)
                elif Local_direction == "straight":
                    self.Qtable[state_key].straight = Qpi+ 1 * (R + GAMMA * actionValue.straight - Qpi)
        elif self.weightUdateCounter < 10: # increment weight update counter
            self.weightUdateCounter +=1
            if((self.gameTotal-2)%100 == 0):
                self.gameTotal = self.gameTotal-1
        else: #reset weight update counter
            if(self.weightsTested == 0):
                self.gameTotal = self.gameTotal-1
                self.weightsTested = 1


            elif(self.weightsTested == 1):    
                self.weightUdateCounter = 0
                self.weightUdate = False
                if((self.gameTotal-2)%100 == 0):
                    self.gameTotal = self.gameTotal-1
        
                
        return Direction

    def gameOver(self):
        # Add any end-of-game updates here (optional)
        super().gameOver()  # Keeps parent's score logging and resetPlayer()
        pass






# class DoubleQlearning(player):

#     def __init__(self, agentType=None, averageScore=0, name=None):
#         super().__init__(agentType="Qlearning", averageScore=averageScore, name=name)

#         self.type = "DoubleQlearning"

#         # One Q-table, multiple state representations
#         self.Qtable = {}

#         # State representations
#         self.keyList = []

#         # Heuristic weights
#         self.huristicWeightList = []

#         # Learning parameters
#         self.learningRate = 0.1
#         self.gamma = GAMMA

#         self.HeadToTailDistance = []

#     class SA_Pair:

#         def __init__(self, left=0, right=0, straight=0):
#             self.left = left
#             self.right = right
#             self.straight = straight

#     # --------------------------------------------------
#     # STATE REPRESENTATIONS
#     # --------------------------------------------------

#     def GetHeadToTailDistance(self, snake):

#         head = snake[0]
#         tail = snake[-1]

#         if self.norm == "L1":
#             return abs(head[0] - tail[0]) + abs(head[1] - tail[1])

#         elif self.norm == "L2":
#             return (
#                 abs(head[0] - tail[0]) ** 2
#                 + abs(head[1] - tail[1]) ** 2
#             )

#         else:
#             return max(
#                 abs(head[0] - tail[0]),
#                 abs(head[1] - tail[1])
#             )

#     def addStats(self, snake, apple, stepCount, score, direction):

#         super().addStats(snake, apple, stepCount, score, direction)

#         self.HeadToTailDistance.append(
#             self.GetHeadToTailDistance(snake)
#         )

#     def GetKeyList(self, snake):

#         apple = self.appleHistory[-1]
#         score = self.scoreHistory[-1] if self.scoreHistory else 0

#         keys = [

#             # Full snake position and apple position
#             (tuple(snake), tuple(apple), snake[0]),

#             # Head-to-tail distance and score
#             (self.GetHeadToTailDistance(snake), score)

#         ]

#         return keys

#     # --------------------------------------------------
#     # Q-TABLE MANAGEMENT
#     # --------------------------------------------------

#     def GetStateValue(self, snake):

#         keys = self.GetKeyList(snake)

#         values = []

#         for key in keys:

#             if key not in self.Qtable:
#                 self.Qtable[key] = self.SA_Pair()

#             q = self.Qtable[key]

#             values.append(
#                 max(q.left, q.right, q.straight)
#             )

#         return values

#     def InitializeWeights(self):

#         if len(self.huristicWeightList) != len(self.keyList):

#             count = len(self.keyList)

#             self.huristicWeightList = [
#                 1 / count for _ in range(count)
#             ]

#     # --------------------------------------------------
#     # ACTION SELECTION
#     # --------------------------------------------------

#     def GetSafeMoves(self):

#         if not self.snakeHistory or not self.snakeHistory[-1]:
#             return []

#         snake = self.snakeHistory[-1]
#         direction = self.directionHistory[-1]

#         inverseDir = (-direction[0], -direction[1])

#         directions = [
#             (0, 1),
#             (0, -1),
#             (1, 0),
#             (-1, 0)
#         ]

#         safeMoves = []

#         for newDirection in directions:

#             if newDirection == inverseDir:
#                 continue

#             snake_copy = moveSnake(snake, newDirection)

#             if not collisionCheck(snake_copy):

#                 localDirection = self.GlobalToLocalDir(newDirection)

#                 safeMoves.append(localDirection)

#         return safeMoves

#     def argMaxList(self, safeMoves):

#         if not safeMoves:
#             return None

#         self.InitializeWeights()

#         # Combined Q-values from all heuristics
#         Q_total = self.SA_Pair()

#         for weight, key in zip(self.huristicWeightList, self.keyList):

#             q = self.Qtable[key]

#             Q_total.left += weight * q.left
#             Q_total.right += weight * q.right
#             Q_total.straight += weight * q.straight

#         # Find the highest-valued safe action
#         maxValue = float("-inf")

#         for direction in safeMoves:

#             if direction == "left":
#                 value = Q_total.left

#             elif direction == "right":
#                 value = Q_total.right

#             else:
#                 value = Q_total.straight

#             maxValue = max(maxValue, value)

#         # Randomly break ties
#         bestDirections = []

#         for direction in safeMoves:

#             if direction == "left":
#                 value = Q_total.left

#             elif direction == "right":
#                 value = Q_total.right

#             else:
#                 value = Q_total.straight

#             if value == maxValue:
#                 bestDirections.append(direction)

#         return random.choice(bestDirections)

#     # --------------------------------------------------
#     # DIRECTION CONVERSION
#     # --------------------------------------------------

#     def GlobalToLocalDir(self, newDirection):

#         cur = self.directionHistory[-1]

#         if cur == newDirection:
#             return "straight"

#         if cur == (0, 1):
#             if newDirection == (1, 0):
#                 return "right"
#             if newDirection == (-1, 0):
#                 return "left"

#         elif cur == (0, -1):
#             if newDirection == (-1, 0):
#                 return "right"
#             if newDirection == (1, 0):
#                 return "left"

#         elif cur == (1, 0):
#             if newDirection == (0, -1):
#                 return "right"
#             if newDirection == (0, 1):
#                 return "left"

#         elif cur == (-1, 0):
#             if newDirection == (0, 1):
#                 return "right"
#             if newDirection == (0, -1):
#                 return "left"

#         return "straight"

#     def LocalToGlobalDir(self, newDirection):

#         cur = self.directionHistory[-1]

#         if newDirection == "straight":
#             return cur

#         if cur == (0, 1):
#             return (1, 0) if newDirection == "right" else (-1, 0)

#         elif cur == (0, -1):
#             return (-1, 0) if newDirection == "right" else (1, 0)

#         elif cur == (1, 0):
#             return (0, -1) if newDirection == "right" else (0, 1)

#         elif cur == (-1, 0):
#             return (0, 1) if newDirection == "right" else (0, -1)

#         return cur

#     # --------------------------------------------------
#     # REWARD
#     # --------------------------------------------------

#     def GetNextReward(self, snake_copy):

#         apple = self.appleHistory[-1]

#         if collisionCheck(snake_copy):
#             return -10

#         if hasEaten(snake_copy, apple):
#             return 10

#         return 0

#     # --------------------------------------------------
#     # EXPLORATION
#     # --------------------------------------------------

#     def explore(self, snake, safeMoves):

#         if not safeMoves:
#             return self.directionHistory[-1]

#         localDirection = random.choice(safeMoves)

#         return self.LocalToGlobalDir(localDirection)

#     # --------------------------------------------------
#     # Q-LEARNING UPDATE
#     # --------------------------------------------------

#     def UpdateQValues(self, oldKeys, nextSnake, action, reward):

#         # If the action ended in a collision, there is no future value
#         if reward < 0:
#             nextValues = [0] * len(oldKeys)

#         else:
#             nextKeys = self.GetKeyList(nextSnake)

#             nextValues = []

#             for key in nextKeys:

#                 if key not in self.Qtable:
#                     self.Qtable[key] = self.SA_Pair()

#                 q = self.Qtable[key]

#                 nextValues.append(
#                     max(q.left, q.right, q.straight)
#                 )

#         # Update each heuristic independently
#         for i, key in enumerate(oldKeys):

#             q = self.Qtable[key]

#             oldValue = getattr(q, action)

#             updatedValue = oldValue + self.learningRate * (
#                 reward + self.gamma * nextValues[i] - oldValue
#             )

#             setattr(q, action, updatedValue)

#     # --------------------------------------------------
#     # MAIN GAME LOOP
#     # --------------------------------------------------

#     def getDirection(self):

#         if not self.snakeHistory or not self.snakeHistory[-1]:
#             return (0, 1)

#         if not self.directionHistory:
#             return (0, 1)

#         snake = self.snakeHistory[-1]

#         # Get current state keys
#         self.keyList = self.GetKeyList(snake)

#         # Initialize Q-table entries
#         self.GetStateValue(snake)

#         # Initialize heuristic weights
#         self.InitializeWeights()

#         # Find safe actions
#         safeMoves = self.GetSafeMoves()

#         if not safeMoves:
#             return self.directionHistory[-1]

#         # Epsilon-greedy action selection
#         if random.random() < EPSILON:

#             Direction = self.explore(snake, safeMoves)

#         else:

#             localDirection = self.argMaxList(safeMoves)

#             Direction = self.LocalToGlobalDir(localDirection)

#         # Determine the action in local coordinates
#         Local_direction = self.GlobalToLocalDir(Direction)

#         # Simulate the chosen move
#         nextSnake = moveSnake(snake, Direction)

#         # Calculate immediate reward
#         reward = self.GetNextReward(nextSnake)

#         # Update all heuristic Q-values
#         self.UpdateQValues(
#             self.keyList,
#             nextSnake,
#             Local_direction,
#             reward
#         )

#         return Direction

#     def gameOver(self):

#         super().gameOver()










#     # def getDirection(self):
#     #     #taask list:
#     #     # 1. simplify the living shit out fo this algroithm
#     #     # 2. add a second q table to make it double q learning

#     #     # move the snake
#     #     # calculate reward
#     #     # add to the q table
#     #             # z=wx+b -> aproximation
#     #             # head to tail distance, 

        
#     #     # Guard: return default direction if history is empty (first tick)
#     #     if not self.snakeHistory or not self.snakeHistory[-1] or not self.directionHistory:
#     #         raise RuntimeError("getDirection called with empty history in qlearning if goes off remove this line from q learning or investigate")
#     #         return (0, 1)
        
#     #     #set params needed
#     #     R = 0
#     #     snake = self.snakeHistory[-1]                                          #this stores the 
#     #     state_key = (tuple(snake), tuple(self.appleHistory[-1]), snake[0])

        

#     #     # Get action and Q values 
#     #     # Qpi = Qpi + learningRate * (R + gama * Vprime - Qpi)
#     #     actionValue, actionValue_ht = self.GetActionValue(snake) #this is next value
#     #     Qpi, Qpi_ht = self.GetStateValue(snake, Local_direction)  ##populate q table + returns value of state in chosen direction (left right straight)



#     #     #("Left", "Right", "straight") -- stores direction of largest Q value on q table
#     #     Local_direction = self.Qtable[state_key].argMax(self.GetSafeMoves(), self) #("Left", "Right", "straight") -- argmax for direction
#     #     Local_direction_ht = self.Qtable_headToTailDistance[(self.GetHeadToTailDistance(snake), self.scoreHistory[-1])].argMax(self.GetSafeMoves(), self) #("Left", "Right", "straight") -- argmax for direction
#     #     Direction = None                                                           # ordered pair or (x,y)        -- stores snake direction



#     #     # move the snake -- explore or exploit returns direction chosen
#     #     explore = random.randint(0,100)/100                     
#     #     if(explore < EPSILON):                              # explore
#     #         #get exploratory direction + new reward
#     #         Direction, R = self.explore(snake)
#     #     else:                                               #exploit
#     #         if(Local_direction == "tie"):                                     #create tie breaker
#     #             Direction = super().getDirection()
#     #         else:
#     #             Direction = self.LocalToGlobalDir(Local_direction)        #no tie breaker needed

#     #         #calgculate total reward
#     #         R = self.GetNextReward(moveSnake(snake,Direction))

#     #     # Local_direction -> (left right or straight) (for next move)
#     #     Local_direction = self.GlobalToLocalDir(Direction)


#     #     #update the Qtable in direction chosen
#     #     # LearningStep = self.Qtable[state_key]
#     #     if Local_direction == "right":
#     #         self.Qtable[state_key].right = Qpi + 1 * (R + GAMMA * actionValue.right - Qpi)
#     #     elif Local_direction == "left":
#     #         self.Qtable[state_key].left = Qpi + 1 * (R + GAMMA * actionValue.left - Qpi)
#     #     elif Local_direction == "straight":
#     #         self.Qtable[state_key].straight = Qpi+ 1 * (R + GAMMA * actionValue.straight - Qpi)

#     #     return Direction

#     # def getDirection(self):
#     #     # task list:
#     #     # 1. simplify the living shit out of this algorithm
#     #     # 2. add a second q table to make it double q learning

#     #     # Guard
#     #     if not self.snakeHistory or not self.snakeHistory[-1] or not self.directionHistory:
#     #         raise RuntimeError(
#     #             "get_direction called with empty history in qlearning if goes off remove this line from q learning or investigate"
#     #         )
#     #         return (0, 1)

#     #     R = 0
#     #     snake = self.snakeHistory[-1]
#     #     state_key = (tuple(snake), tuple(self.appleHistory[-1]), snake[0])

#     #     actionValue = self.GetActionValue(snake)
#     #     Qpi = self.GetStateValue(snake)

#     #     safeMoves = self.GetSafeMoves()
#     #     DirectionString = self.Qtable[state_key].argMax(safeMoves, self)

#     #     explore = random.randint(0, 100) / 100

#     #     if explore < EPSILON:
#     #         Direction = self.LocalToGlobalDir("straight")  # replace with real exploration
#     #         R = self.GetNextReward(moveSnake(snake, Direction))
#     #     else:
#     #         if DirectionString == "tie":
#     #             Direction = super().getDirection()
#     #         else:
#     #             Direction = self.LocalToGlobalDir(DirectionString)

#     #     R = self.GetNextReward(moveSnake(snake, Direction))

#     #     Local_direction = self.GlobalToLocalDir(Direction)

#     #     LearningStep = self.Qtable[state_key]
#     #     old_q = getattr(LearningStep, Local_direction)
#     #     next_q = getattr(actionValue, Local_direction)
#     #     if R < 0:
#     #         next_q = 0

#     #     updated_q = old_q + 1 * (R + GAMMA * next_q - old_q)

#     #     if Local_direction == "right":
#     #         LearningStep.right = updated_q
#     #     elif Local_direction == "left":
#     #         LearningStep.left = updated_q
#     #     elif Local_direction == "straight":
#     #         LearningStep.straight = updated_q

#     #     return Direction





# # class DeepQLearning(player):

#     # Reward (R ):                    R(x) = + or - 10 based on distance   --done
#     # State Value (V):                V(s) = max Q(s,a)  --done
#     # Action Value (Q):               Q(s,a) = E[R + γV(s')]      --done
#     # Q-Learning Update Equation:     Q(s,a) = Q(s,a) + α[R + γ  V(s) - Q(s,a)]


#     # def __init__(self, agentType=None, averageScore=0, name=None):
#     #     super().__init__(agentType="Qlearning", averageScore=averageScore, name=name)
#     #     # self.type = ""
#     #     # Add any custom attributes you need here (e.g., tables, hyperparameters)            

#     #     # NEW KEY PAIR CODE: dictionary_capitals['State'] = 'SA pair'
#     #     self.Qtable = {} #makes a dictionary to store the q values
#     #     # modified to work with q table
#     # def addStats(self, snake, apple, stepCount, score, direction):
#     #     # super().addStats(snake, apple, stepCount, score, direction)
#     #     super().addStats(snake, apple, stepCount, score, direction)




#     # # def makeNetwork(self):
#     # #     # Network defined by the Deepmind paper
#     # #     return keras.Sequential(
#     # #         [
#     # #             layers.Lambda(
#     # #                 lambda tensor: keras.ops.transpose(tensor, [0, 2, 3, 1]),
#     # #                 output_shape=(84, 84, 4),
#     # #                 input_shape=(4, 84, 84),
#     # #             ),
#     # #             # Convolutions on the frames on the screen
#     # #             layers.Conv2D(32, 8, strides=4, activation="relu", input_shape=(4, GRID_SIZE[0], GRID_SIZE[1])),
#     # #             layers.Conv2D(64, 4, strides=2, activation="relu"),
#     # #             layers.Conv2D(64, 3, strides=1, activation="relu"),
#     # #             layers.Flatten(),
#     # #             layers.Dense(512, activation="relu"),
#     # #             layers.Dense(3, activation="linear"), #3 is for the number of actions
#     # #         ]
#     # #     )
    
    
    
#     # #data structure that stores values needed
#     # class SA_Pair:
            
#     #     def __init__(self, left,right,straight):
#     #         #Values of actions 
#     #         self.left = left
#     #         self.right = right
#     #         self.straight = straight
#     #     def argMax(self):
#     #         if self.left > self.right and self.left > self.straight:
#     #             return "left"
#     #         elif self.right > self.left and self.right > self.straight:
#     #             return "right"
#     #         elif self.straight > self.left and self.straight > self.right:
#     #             return "straight"
#     #         else:

#     #             max_value = max(self.left, self.right, self.straight)
#     #             tied_directions = []

#     #             if self.left == max_value:
#     #                 tied_directions.append("left")
#     #             if self.right == max_value:
#     #                 tied_directions.append("right")
#     #             if self.straight == max_value:
#     #                 tied_directions.append("straight")
#     #                     # Handle ties
#     #             return random.choice(tied_directions)                                                             

    
#     # # tells the agent if direction is left right or straight
#     # def GlobalToLocalDir(self, newDirection):
#     #     if not self.directionHistory:
#     #         return "straight"
#     #     cur = self.directionHistory[-1]
#     #     if cur == newDirection:
#     #         return "straight"
#     #     if cur == (0,1):
#     #         if newDirection == (1,0):
#     #             return "right"
#     #         elif newDirection == (-1,0):
#     #             return "left"
#     #     elif cur == (0,-1):
#     #         if newDirection == (-1, 0):
#     #             return "right"
#     #         elif newDirection == (1,0):
#     #             return "left"
#     #     elif cur == (1,0):
#     #         if newDirection == (0, -1):
#     #             return "right"
#     #         elif newDirection == (0, 1):
#     #             return "left"
#     #     elif cur == (-1,0):
#     #         if newDirection == (0, 1):
#     #             return "right"
#     #         elif newDirection == (0, -1):
#     #             return "left"
#     #     print("going straight debug statement")
#     #     return "straight"


#     # def LocalToGlobalDir(self, newDirection):
#     #     cur = self.directionHistory[-1]
#     #     if "straight" == newDirection:
#     #         return cur
#     #     if cur == (0,1):
#     #         if newDirection == "right":
#     #             return (1,0)
#     #         elif newDirection == "left":
#     #             return (-1,0)
#     #     elif cur == (0,-1):
#     #         if newDirection == "right":
#     #             return (-1, 0)
#     #         elif newDirection == "left":
#     #             return (1,0)
#     #     elif cur == (1,0):
#     #         if newDirection == "right":
#     #             return (0, -1)
#     #         elif newDirection == "left":
#     #             return (0, 1)
#     #     elif cur == (-1,0):
#     #         if newDirection == "right":
#     #             return (0, 1)
#     #         elif newDirection == "left":
#     #             return (0, -1)
#     #     return cur


#     # # value of current state not needed i think. V(s) = max Q(s,a)
#     # def GetStateValue(self, snake):#--done

#     #     #get the Q value 
#     #     Q_value = self.Qtable.get((tuple(snake), tuple(self.appleHistory[-1]), snake[0]))

#     #     #if it is a new state, (None) and populate Q table
#     #     if(Q_value == None):
#     #         self.Qtable[(tuple(snake), tuple(self.appleHistory[-1]), snake[0])] =  self.__class__.SA_Pair(0,0,0)
#     #         Q_value = self.Qtable.get((tuple(snake), tuple(self.appleHistory[-1]), snake[0])) #

#     #     #return the max value 
#     #     return max(Q_value.right, Q_value.left, Q_value.straight) 

#     # #  Action Value (Q):               Q(s,a) = E[R + γV(s')]
#     # def GetActionValue(self, snake_copy): #get the direction
#     #     # returns the future reward of next state
#     #     Q_Table_Right, Q_Table_Left, Q_Table_Straight = 0,0,0

#     #             #Get Straight, Right, and Left
#     #     GoLeft = self.LocalToGlobalDir("left")
#     #     GoRight = self.LocalToGlobalDir("right")
#     #     GoStraight = self.LocalToGlobalDir("straight")

#     #     #Get Action Values in all 3 directions    
#     #     Q_Table_Left = self.GetStateValue(moveSnake(snake_copy,GoLeft))
#     #     Q_Table_Right = self.GetStateValue(moveSnake(snake_copy, GoRight))
#     #     Q_Table_Straight = self.GetStateValue(moveSnake(snake_copy,GoStraight))

#     #     return self.__class__.SA_Pair(Q_Table_Left,Q_Table_Right,Q_Table_Straight) 

#     #     # # what is the value of the move we just took
#     #     # apple = self.appleHistory[-1] #get current apple location

#     #     # reward = 0
#     #     # if hasEaten(snake_copy, apple):    #eats
#     #     #     reward =  10
#     #     # elif collisionCheck(snake_copy): #death
#     #     #     reward = -10

#     #     # return self.GetStateValue(snake)


#     #     # value = self.GetStateValue(snake_copy)
#     #     # # gama = 0.1
#     #     # # print(reward, "reward")
#     #     # # print(value, "value")
#     #     # return reward# + gama*value


    
#     # # #does reward after moving snake
#     # def GetNextReward(self,snake_copy):
#     #     apple = self.appleHistory[-1] #get current apple location

#     #     if hasEaten(snake_copy, apple):    #eats
#     #         return 10
#     #     elif collisionCheck(snake_copy): #death
#     #         return -10
#     #     else:
#     #         return 0                #doesn't eat or die



#     #     #  Q(s,a) = Q(s,a) + α[vpi(s) - Q(s,a)]
#     # def getDirection(self):
#     #     # Write your own decision logic here
#     #     # You still have access to self.snakeHistory, self.appleHistory, etc.
#     #     # gama done in function












#         #         # In the Deepmind paper they use RMSProp however then Adam optimizer
#         # # improves training time
#         # optimizer = keras.optimizers.Adam(learning_rate=0.00025, clipnorm=1.0)

#         # # Experience replay buffers
#         # action_history = []
#         # state_history = []
#         # state_next_history = []
#         # rewards_history = []
#         # done_history = []


#         # episode_reward_history = []
#         # running_reward = 0
#         # episode_count = 0
#         # frame_count = 0
#         # # Number of frames to take random action and observe output
#         # epsilon_random_frames = 50000

#         # # Number of frames for exploration
#         # epsilon_greedy_frames = 1000000.0
#         # # Maximum replay length
#         # # Note: The Deepmind paper suggests 1000000 however this causes memory issues
#         # max_memory_length = 100000
#         # # Train the model after 4 actions
#         # update_after_actions = 4
#         # # How often to update the target network
#         # update_target_network = 10000
#         # # Using huber loss for stability
#         # loss_function = keras.losses.Huber()
#         # num_actions = 3

#         # while True:
#         #     observation, _ = env.reset() # observation means that the snake is showing the current observed state
#         #     state = np.array(observation)
#         #     episode_reward = 0

#         #     for timestep in range(1, max_steps_per_episode):
#         #         frame_count += 1

#         #         # Use epsilon-greedy for exploration
#         #         if frame_count < epsilon_random_frames or epsilon > np.random.rand(1)[0]:
#         #             # Take random action
#         #             action = np.random.choice(num_actions)
#         #         else:
#         #             # Predict action Q-values
#         #             # From environment state
#         #             state_tensor = keras.ops.convert_to_tensor(state)
#         #             state_tensor = keras.ops.expand_dims(state_tensor, 0)
#         #             action_probs = model(state_tensor, training=False)
#         #             # Take best action
#         #             action = keras.ops.argmax(action_probs[0]).numpy()

#         #         # Decay probability of taking random action
#         #         epsilon -= epsilon_interval / epsilon_greedy_frames
#         #         epsilon = max(epsilon, epsilon_min)

#         #         # Apply the sampled action in our environment
#         #         state_next, reward, done, _, _ = env.step(action)
#         #         state_next = np.array(state_next)

#         #         episode_reward += reward

#         #         # Save actions and states in replay buffer
#         #         action_history.append(action)
#         #         state_history.append(state)
#         #         state_next_history.append(state_next)
#         #         done_history.append(done)
#         #         rewards_history.append(reward)
#         #         state = state_next

#         #         # Update every fourth frame and once batch size is over 32
#         #         if frame_count % update_after_actions == 0 and len(done_history) > batch_size:
#         #             # Get indices of samples for replay buffers
#         #             indices = np.random.choice(range(len(done_history)), size=batch_size)

#         #             # Using list comprehension to sample from replay buffer
#         #             state_sample = np.array([state_history[i] for i in indices])
#         #             state_next_sample = np.array([state_next_history[i] for i in indices])
#         #             rewards_sample = [rewards_history[i] for i in indices]
#         #             action_sample = [action_history[i] for i in indices]
#         #             done_sample = keras.ops.convert_to_tensor(
#         #                 [float(done_history[i]) for i in indices]
#         #             )

#         #             # Build the updated Q-values for the sampled future states
#         #             # Use the target model for stability
#         #             future_rewards = model_target.predict(state_next_sample)
#         #             # Q value = reward + discount factor * expected future reward
#         #             updated_q_values = rewards_sample + gamma * keras.ops.amax(
#         #                 future_rewards, axis=1
#         #             )

#         #             # If final frame set the last value to -1
#         #             updated_q_values = updated_q_values * (1 - done_sample) - done_sample

#         #             # Create a mask so we only calculate loss on the updated Q-values
#         #             masks = keras.ops.one_hot(action_sample, num_actions)

#         #             with tf.GradientTape() as tape:
#         #                 # Train the model on the states and updated Q-values
#         #                 q_values = model(state_sample)

#         #                 # Apply the masks to the Q-values to get the Q-value for action taken
#         #                 q_action = keras.ops.sum(keras.ops.multiply(q_values, masks), axis=1)
#         #                 # Calculate loss between new Q-value and old Q-value
#         #                 loss = loss_function(updated_q_values, q_action)

#         #             # Backpropagation
#         #             grads = tape.gradient(loss, model.trainable_variables)
#         #             optimizer.apply_gradients(zip(grads, model.trainable_variables))

#         #         if frame_count % update_target_network == 0:
#         #             # update the the target network with new weights
#         #             model_target.set_weights(model.get_weights())
#         #             # Log details
#         #             template = "running reward: {:.2f} at episode {}, frame count {}"
#         #             print(template.format(running_reward, episode_count, frame_count))

#         #         # Limit the state and reward history
#         #         if len(rewards_history) > max_memory_length:
#         #             del rewards_history[:1]
#         #             del state_history[:1]
#         #             del state_next_history[:1]
#         #             del action_history[:1]
#         #             del done_history[:1]

#         #         if done:
#         #             break

#         #     # Update running reward to check condition for solving
#         #     episode_reward_history.append(episode_reward)
#         #     if len(episode_reward_history) > 100:
#         #         del episode_reward_history[:1]
#         #     running_reward = np.mean(episode_reward_history)

#         #     episode_count += 1

#         #     if running_reward > 40:  # Condition to consider the task solved
#         #         print("Solved at episode {}!".format(episode_count))
#         #         break

#         #     if (max_episodes > 0 and episode_count >= max_episodes):  # Maximum number of episodes reached
#         #         print("Stopped at episode {}!".format(episode_count))
#         #         break









            
#         snake = self.snakeHistory[-1]
#         left, right, straight = 0, 0, 0

#         # reward + future reward
#         Qpi = self.GetStateValue(snake) #this is old_q
#         actionValue = self.GetActionValue(snake) #this is next value

#         learningRate = 0.1
#         gama = 0.9

#         R = 0
#         explore = random.randint(0,100)
#         Direction = None
#         # Local_direction = actionValue.argMax()
#         if not self.directionHistory:
#             return (0, 1)
#         if not self.snakeHistory or not self.snakeHistory[-1]:
#             return (0, 1)
#         if self.appleHistory:
#             state_key = (tuple(snake), tuple(self.appleHistory[-1]), snake[0])
#         else:
#             state_key = (tuple(snake), (0, 0), snake[0])
#         if state_key not in self.Qtable:
#             return (0, 1)
#         Local_direction = self.Qtable[state_key].argMax()



#         #  Qpi + alpha * (R + gama * Qprime-Qpi)

#         # move the snake
#         # calculate reward
#         # add to the q table

#         # move the snake
#         if(explore < 10):                              # explore
#             god = random.randint(1,3)
#             counter = 0
#             def GetRandom(counter=0, choice=None):
#                 R = 0
#                 god = ((choice+counter) % 3)+1
#                 if god == 1:
#                     Direction = self.LocalToGlobalDir("left")
#                 elif god == 2:
#                     Direction = self.LocalToGlobalDir("right")
#                 elif god == 3:
#                     Direction = self.LocalToGlobalDir("straight")
#                 R = self.GetNextReward(moveSnake(snake, Direction)) #move snake in decided direction
#                 #try every other number combo
#                 if R < 0 and counter <= 4:
#                     return GetRandom(counter+1, choice)
#                 return Direction, R
#             decision, R = GetRandom(counter,god)

#         else: #exploit
#             #calculate the reward -- we already know the direction, so one calculation

#             if(Local_direction == "tie"):                                 #create tie breaker
#                 Direction = super().getDirection()
#             else:
#                 Direction = self.LocalToGlobalDir(Local_direction)        #no tie breaker needed
            
#             #calgculate total reward
#             R = self.GetNextReward(moveSnake(snake,Direction))

#         #edit GlobalToLocal of the Direction
#         #last step: calculate reward and step for the new state being edited

#         # move the snake 
#         # get the rewaard
        
#         # Q(S,A)←Q(S,A)+α(R+γQ(S′,A′)−Q(S,A))
#         # get the td loss


#         # old_q = selected_action_value
#         # next_value = 0 if game_over else max(next_state_action_values)
#         # new_q = old_q + alpha * (reward + gamma * nxext_value - old_q)




#         # Local_direction = self.GlobalToLocalDir(Direction)
#         # key = (tuple(snake), tuple(self.appleHistory[-1]), snake[0])
#         # LearningStep = self.Qtable[key]

#         # old_q = getattr(LearningStep, Local_direction)
#         # next_value = getattr(actionValue, Local_direction)

#         # if R == -10:  # collision ends the episode
#         #     next_value = 0

#         # new_q = old_q + learningRate * (R + gama * next_value - old_q)
#         # setattr(LearningStep, Local_direction, new_q)

#         Local_direction = self.GlobalToLocalDir(Direction)
#         Vprime = max(actionValue.left, actionValue.right, actionValue.straight)
#         Qpi = Qpi + learningRate*(R+gama*Vprime-Qpi)
#         #this solution might ignore the action value of the exploration step but does calcualte the reward for this step
#         # Qtable.get()
#         LearningStep = self.Qtable.get((tuple(snake), tuple(self.appleHistory[-1]), snake[0]))
#         if(Local_direction == "right"):
#             LearningStep.right = Qpi
#         elif(Local_direction == "left"):
#             LearningStep.left = Qpi
#         elif(Local_direction == "straight"):
#             LearningStep.straight = Qpi
#         else:
#             raise RuntimeError("there is a major error on  get direction in Qlearning", Local_direction)
        
#         #set value to learned value 
#         self.Qtable[(tuple(snake), tuple(self.appleHistory[-1]), snake[0])] = LearningStep
        
#         return Direction


        

#         # update the action value
#         # if(Local_direction == "left"):
#         #     left =  Qpi + learningRate*(R + gama*Qprime.left - Qpi)
#         #     right = Qprime.right
#         #     straight = Qprime.straight
#         # elif(Local_direction == "right"):
#         #     left =  Qprime.left
#         #     right = Qpi + learningRate*(R + gama*Qprime.right - Qpi)
#         #     straight = Qprime.straight
#         # elif Local_direction == "straight":
#         #     right = Qprime.right
#         #     left =  Qprime.left
#         #     straight = Qpi + learningRate*(R + gama*Qprime.straight - Qpi)

        
#         # reward = self.__class__.SA_Pair(left,right,straight)
#         # self.Qtable[((tuple(snake), tuple(self.appleHistory[-1]), tuple(snake[-1])))] = reward
#         # return Direction 
        










#                 #Get Straight, Right, and Left
#         # GoLeft = self.LocalToGlobalDir("left")
#         # GoRight = self.LocalToGlobalDir("right")
#         # GoStraight = self.LocalToGlobalDir("straight")

#         # #Get Action Values in all 3 directions    
#         # Q_Table_Left = self.GetStateValue(moveSnake(snake_copy,GoLeft))
#         # Q_Table_Right = self.GetStateValue(moveSnake(snake_copy, GoRight))
#         # Q_Table_Straight = self.GetStateValue(moveSnake(snake_copy,GoStraight))



#         # #move snake 
#         # if(explore < 10):
#         #         god = random.randint(1,3)
#         #         Direction = super().getDirection()
                
#         # else:
#         #         if Local_direction != "tie":
#         #             Direction =  self.LocalToGlobalDir(Local_direction)
#         #             R = self.GetNextReward(moveSnake(snake, self.LocalToGlobalDir(Local_direction)))
#         #         else:
#         #             Direction =  super().getDirection()#self.directionHistory[-1]
#         #             R = self.GetNextReward(moveSnake(snake, super().getDirection()))

#         # # MaxQprime = max(Qprime.left, Qprime.right, Qprime.straight)        

        
#         # # Qpi + alpha * (R + gama * Qprime-Qpi)



    
#                 # if reward.left >reward.straight and reward.right > reward.straight:
#                 #     Direction =  self.LocalToGlobalDir("straight")
                
#                 # elif reward.right > reward.left and  reward.straight > reward.left:
#                 #     Direction =  self.LocalToGlobalDir("left")

#                 # elif reward.straight > reward.right and reward.left > reward.right:
#                 #     Direction =  self.LocalToGlobalDir("right")
#                 # else:
#                 #     Direction =  super().getDirection()#self.directionHistory[-1]

        



        
        
#         # this has no directin safety so it can drive it into a wall. OOOPS 
#         # QL will fix it? I hope
 
            



        

#         # Q(S_t, A_t) ← Q(S_t, A_t) + α[R_(t+1) + γ max_a (Q(S_(t+1), a) - Q(S_t, A_t))]


#         # pass



#     def gameOver(self):
#         # Add any end-of-game updates here (optional)
#         super().gameOver()  # Keeps parent's score logging and resetPlayer()
#         pass




# #add the fruit fly stuff to the code
# import sys
# sys.path.insert(0, '/Users/joshua/Downloads/Snake-bot--main/fly-connectome-learning')
# from flylearn import load, select, shuffled_targets, cell_type, MushroomBody, overlap, ConnectomeSnakeAdapter

                          
# #ai prototype 
# GRID_SIZE_MAP = {
#     "small": (4, 4),
#     "medium": (10, 10),
#     "large": (20, 20),
#     "extra large": (50, 50),
# }


# #ai prototype
# class FruitFly(player):
#     """Explore safe moves with tabular Q-learning and connectome feedback."""

#     ACTIONS = ("straight", "left", "right")

#     def __init__(self, agentType=None, averageScore=0, name=None, grid_size="large"):
#         super().__init__(agentType="FruitFly", averageScore=averageScore, name=name)
#         self.type = "FruitFly"
#         if grid_size not in GRID_SIZE_MAP:
#             raise ValueError(f"Unknown grid size: {grid_size!r}")
#         self.adapter = ConnectomeSnakeAdapter(gridsizes=GRID_SIZE_MAP, seed=1)
#         self.grid_size = grid_size
#         self.q_table = {}
#         self.alpha = 0.2
#         self.gamma = 0.9
#         self.epsilon = 0.4
#         self.min_epsilon = 0.05
#         self.epsilon_decay = 0.9995
#         self.visit_counts = {}
#         self.last_transition = None
#         self.last_state = None
#         self.last_apple = None
#         self.steps_since_apple = 0
#         self.episode_steps = 0
#         self.episode_scores = []
#         self.games_completed = 0
#         self.q_updates = 0

#     def getDirection(self):
#         """Returns (dx, dy) direction."""
#         if (
#             not self.snakeHistory
#             or not self.snakeHistory[-1]
#             or not self.appleHistory
#             or not self.directionHistory
#         ):
#             return (0, 1)

#         if GRID_SIZE not in GRID_SIZE_MAP.values():
#             raise ValueError(f"Unsupported game grid size: {GRID_SIZE!r}")
#         self.grid_size = next(
#             name for name, dimensions in GRID_SIZE_MAP.items()
#             if dimensions == GRID_SIZE
#         )

#         snake = []
#         for x, y in self.snakeHistory[-1]:
#             if int(x) != x or int(y) != y:
#                 raise ValueError("Snake coordinates must be whole numbers")
#             snake.append((int(x), int(y)))
#         apple = tuple(self.AppleList[-1]) if self.AppleList else tuple(self.appleHistory[-1])

#         if self.last_state is not None:
#             ate_apple = apple != self.last_apple
#             if not ate_apple and snake and self.last_apple is not None:
#                 ate_apple = snake[0] == self.last_apple
#             self.feedback(ate_apple)
#             width, height = GRID_SIZE_MAP[self.grid_size]
#             step_limit = min(10000, max(64, width * height * 4))
#             if self.steps_since_apple > step_limit:
#                 head_x, head_y = snake[0]
#                 wall_moves = (
#                     (-head_x - 1, 0),
#                     (width - head_x, 0),
#                     (0, -head_y - 1),
#                     (0, height - head_y),
#                 )
#                 return min(wall_moves, key=lambda move: abs(move[0]) + abs(move[1]))

#         if apple in snake:
#             apple = self._safe_apple(snake)
#             if apple is None:
#                 return tuple(self.directionHistory[-1])

#         direction = tuple(int(value) for value in self.directionHistory[-1])
#         if direction not in ((0, 1), (0, -1), (1, 0), (-1, 0)):
#             direction = (0, 1)

#         candidates = self._candidate_actions(snake, apple, direction)
#         if not candidates:
#             self.last_state = (snake, apple)
#             self.last_apple = apple
#             return direction

#         state_key = self._state_key(
#             snake, apple, direction, tuple(candidate[0] for candidate in candidates)
#         )
#         values = []
#         for candidate in candidates:
#             name, next_direction, new_snake, eating, new_head, _ = candidate
#             bio_value = 0.0
#             if not eating:
#                 bio_value = self.adaptear.get_output(
#                     snake=new_snake,
#                     apple=apple,
#                     gridsize=self.grid_size,
#                 )
#             visits_key = (new_head, next_direction, apple)
#             visits = self.visit_counts.get(visits_key, 0)
#             q_value = self.q_table.get((state_key, name), 0.0)
#             values.append((candidate, q_value, bio_value, visits))

#         bio_values = [value[2] for value in values]
#         bio_min = min(bio_values)
#         bio_range = max(bio_values) - bio_min
#         ranked = []
#         for candidate, q_value, bio_value, visits in values:
#             bio_preference = (bio_value - bio_min) / bio_range if bio_range else 0.0
#             utility = q_value + 0.05 * bio_preference - 0.5 * min(visits, 10)
#             ranked.append((utility, candidate))

#         least_visited = min(
#             self.visit_counts.get((candidate[4], candidate[1], apple), 0)
#             for _, candidate in ranked
#         )
#         exploration_choices = [
#             candidate for _, candidate in ranked
#             if self.visit_counts.get((candidate[4], candidate[1], apple), 0) == least_visited
#         ]
#         if random.random() < self.epsilon:
#             chosen = random.choice(exploration_choices)
#         else:
#             _, chosen = max(ranked, key=lambda item: item[0])

#         name, next_direction, new_snake, eating, new_head, _ = chosen
#         width, height = GRID_SIZE_MAP[self.grid_size]
#         next_apple = apple
#         if eating and len(new_snake) < width * height:
#             next_apple = self._safe_apple(new_snake)
#         self.last_state = (new_snake, next_apple)
#         self.last_apple = apple
#         self.last_transition = (state_key, name)
#         visits_key = (new_head, next_direction, apple)
#         self.visit_counts[visits_key] = self.visit_counts.get(visits_key, 0) + 1
#         self.epsilon = max(self.min_epsilon, self.epsilon * self.epsilon_decay)
#         return next_direction

#     def feedback(self, ate_apple, on_death=False):
#         """Call after the snake moves. ate_apple = True/False."""
#         if self.last_state is None and self.last_transition is None:
#             return

#         current_snake = [
#             (int(x), int(y)) for x, y in self.snakeHistory[-1]
#         ] if self.snakeHistory and self.snakeHistory[-1] else []
#         current_apple = (
#             tuple(self.AppleList[-1])
#             if self.AppleList
#             else tuple(self.appleHistory[-1]) if self.appleHistory else None
#         )
#         if self.last_transition is not None:
#             state_key, action = self.last_transition
#             if on_death:
#                 reward = -1.0
#             elif ate_apple:
#                 reward = 1.0
#             else:
#                 reward = -0.01

#             next_value = 0.0
#             if current_snake and current_apple is not None and not on_death:
#                 current_direction = tuple(int(value) for value in self.directionHistory[-1])
#                 next_candidates = self._candidate_actions(
#                     current_snake, current_apple, current_direction
#                 )
#                 if next_candidates:
#                     next_key = self._state_key(
#                         current_snake,
#                         current_apple,
#                         current_direction,
#                         tuple(candidate[0] for candidate in next_candidates),
#                     )
#                     next_value = max(
#                         self.q_table.get((next_key, candidate[0]), 0.0)
#                         for candidate in next_candidates
#                     )
#             old_value = self.q_table.get((state_key, action), 0.0)
#             self.q_table[(state_key, action)] = old_value + self.alpha * (
#                 reward + self.gamma * next_value - old_value
#             )
#             self.q_updates += 1

#         if self.last_state is not None:
#             snake, previous_apple = self.last_state
#             apple = current_apple if current_apple is not None else previous_apple
#             if apple is None or apple in snake:
#                 apple = self._safe_apple(snake)
#             if apple is not None:
#                 self.adapter.get_output(
#                     snake=snake,
#                     apple=apple,
#                     gridsize=self.grid_size,
#                 )
#                 if ate_apple:
#                     self.adapter.reward()
#                 elif on_death:
#                     self.adapter.punish()

#         if ate_apple:
#             self.steps_since_apple = 0
#         else:
#             self.steps_since_apple += 1
#         self.episode_steps += 1
#         self.last_transition = None
#         self.last_state = None
#         self.last_apple = None

#     def on_death(self):
#         """Call when snake dies."""
#         self.feedback(False, on_death=True)

#     def reset(self):
#         """Reset the fly's memory."""
#         self.adapter.reset()
#         self.q_table.clear()
#         self.visit_counts.clear()
#         self.epsilon = 0.4
#         self.last_transition = None
#         self.last_state = None
#         self.last_apple = None
#         self.steps_since_apple = 0
#         self.episode_steps = 0
#         self.episode_scores.clear()
#         self.games_completed = 0
#         self.q_updates = 0

#     def resetPlayer(self):
#         super().resetPlayer()
#         self.visit_counts.clear()
#         self.last_transition = None
#         self.last_state = None
#         self.last_apple = None
#         self.steps_since_apple = 0
#         self.episode_steps = 0

#     def gameOver(self):
#         self.on_death()
#         score = self.scoreHistory[-1] if self.scoreHistory else 0
#         self.games_completed += 1
#         self.episode_scores.append(score)
#         if self.games_completed % 10 == 0:
#             recent_scores = self.episode_scores[-10:]
#             average_score = sum(recent_scores) / len(recent_scores)
#             progress = ""
#             if self.games_completed >= 20:
#                 previous_scores = self.episode_scores[-20:-10]
#                 previous_average = sum(previous_scores) / len(previous_scores)
#                 progress = f" change_vs_previous_10={average_score - previous_average:+.1f}"
#             print(
#                 f"FruitFly games={self.games_completed} "
#                 f"average_score_last_10={average_score:.1f}{progress} "
#                 f"epsilon={self.epsilon:.3f} "
#                 f"q_states={len(self.q_table)} q_updates={self.q_updates}"
#             )
#         self.visit_counts.clear()
#         self.steps_since_apple = 0
#         return super().gameOver()

#     def _candidate_actions(self, snake, apple, direction):
#         directions = {
#             "straight": direction,
#             "left": (-direction[1], direction[0]),
#             "right": (direction[1], -direction[0]),
#         }
#         candidates = []
#         for name in self.ACTIONS:
#             next_direction = directions[name]
#             head = snake[0]
#             new_head = (head[0] + next_direction[0], head[1] + next_direction[1])
#             eating = new_head == apple
#             new_snake = [new_head] + (snake if eating else snake[:-1])
#             if not self._is_collision(new_snake):
#                 candidates.append((name, next_direction, new_snake, eating, new_head, 0))
#         return candidates

#     def _state_key(self, snake, apple, direction, legal_actions):
#         head = snake[0]
#         dx = apple[0] - head[0]
#         dy = apple[1] - head[1]
#         return (
#             direction,
#             (0 if dx == 0 else 1 if dx > 0 else -1,
#              0 if dy == 0 else 1 if dy > 0 else -1),
#             min(len(snake), 10),
#             legal_actions,
#         )

#     def _is_collision(self, new_snake):
#         head = new_snake[0]
#         width, height = GRID_SIZE_MAP[self.grid_size]
#         if head[0] < 0 or head[0] >= width or head[1] < 0 or head[1] >= height:
#             return True
#         return head in new_snake[1:]

#     def _safe_apple(self, snake):
#         width, height = GRID_SIZE_MAP[self.grid_size]
#         occupied = set(snake)
#         available = [
#             (x, y)
#             for x in range(width)
#             for y in range(height)
#             if (x, y) not in occupied
#         ]
#         return random.choice(available) if available else None
                         

# # class Qlearning(player):
# #     ACTIONS = [(0, 1), (0, -1), (1, 0), (-1, 0)]

# #     def __init__(
# #         self,
# #         agentType="q_learning",
# #         averageScore=0,
# #         name="QLearningAgent",
# #         alpha=0.1,      # Learning rate
# #         gamma=0.9,      # Discount factor (overrides global GAMMA=0 if desired)
# #         epsilon=0.3,    # Initial exploration rate
# #         epsilon_min=0.01,
# #         epsilon_decay=0.995,
# #     ):
# #         super().__init__(agentType=agentType, averageScore=averageScore, name=name)
# #         self.alpha = alpha
# #         self.gamma = gamma
# #         self.epsilon = epsilon
# #         self.epsilon_min = epsilon_min
# #         self.epsilon_decay = epsilon_decay

# #         # Maps state_tuple -> [q_val for each action in ACTIONS]
# #         self.q_table = {}
# #         self.last_state = None
# #         self.last_action_idx = None
# #         self.prev_score = 0

# #     def _get_q_values(self, state):
# #         if state not in self.q_table:
# #             self.q_table[state] = [0.0 for _ in self.ACTIONS]
# #         return self.q_table[state]

# #     def _valid_actions(self, snake, current_dir):
# #         inverse_dir = (-current_dir[0], -current_dir[1])
# #         valid = []
# #         for idx, act in enumerate(self.ACTIONS):
# #             if act == inverse_dir:
# #                 continue
# #             next_snake = moveSnake(snake, act)
# #             if not collisionCheck(next_snake):
# #                 valid.append(idx)
# #         return valid if valid else [0]

# #     def get_state(self, snake, apple, current_dir):
# #         head = snake[0]

# #         # Left and right relative to current_dir (dx, dy)
# #         dx, dy = current_dir
# #         left_dir = (dy, -dx)
# #         right_dir = (-dy, dx)

# #         danger_straight = int(collisionCheck(moveSnake(snake, current_dir)))
# #         danger_left = int(collisionCheck(moveSnake(snake, left_dir)))
# #         danger_right = int(collisionCheck(moveSnake(snake, right_dir)))

# #         apple_dx = 0 if apple[0] == head[0] else (1 if apple[0] > head[0] else -1)
# #         apple_dy = 0 if apple[1] == head[1] else (1 if apple[1] > head[1] else -1)

# #         return (
# #             danger_straight,
# #             danger_left,
# #             danger_right,
# #             dx,
# #             dy,
# #             apple_dx,
# #             apple_dy,
# #         )

# #     def _update_q(self, state, action_idx, reward, next_state, done):
# #         q_vals = self._get_q_values(state)
# #         next_q_vals = self._get_q_values(next_state)

# #         target = reward if done else reward + self.gamma * max(next_q_vals)
# #         q_vals[action_idx] += self.alpha * (target - q_vals[action_idx])

# #     def getDirection(self):
# #         if not self.snakeHistory or not self.snakeHistory[-1] or not self.appleHistory:
# #             return (0, 1)

# #         snake = self.snakeHistory[-1]
# #         apple = self.appleHistory[-1]
# #         current_dir = self.directionHistory[-1] if self.directionHistory else (0, 1)
# #         current_score = self.scoreHistory[-1] if self.scoreHistory else 0

# #         state = self.get_state(snake, apple, current_dir)

# #         # Complete the transition from the previous step
# #         if self.last_state is not None and self.last_action_idx is not None:
# #             ate_apple = current_score > self.prev_score
# #             reward = 10.0 if ate_apple else -0.1
# #             self._update_q(self.last_state, self.last_action_idx, reward, state, done=False)

# #         self.prev_score = current_score

# #         valid_indices = self._valid_actions(snake, current_dir)

# #         # Epsilon-greedy action selection among non-fatal moves
# #         if random.random() < self.epsilon:
# #             chosen_idx = random.choice(valid_indices)
# #         else:
# #             q_vals = self._get_q_values(state)
# #             chosen_idx = max(valid_indices, key=lambda i: q_vals[i])

# #         self.last_state = state
# #         self.last_action_idx = chosen_idx
# #         return self.ACTIONS[chosen_idx]

# #     def gameOver(self):
# #         # Penalize terminal state if we made a move right before dying
# #         if self.last_state is not None and self.last_action_idx is not None:
# #             self._update_q(
# #                 self.last_state,
# #                 self.last_action_idx,
# #                 reward=-10.0,
# #                 next_state=self.last_state,
# #                 done=True,
# #             )

# #         self.last_state = None
# #         self.last_action_idx = None
# #         self.prev_score = 0
# #         self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)

# #         super().gameOver()
# # #move all player stats into the player object
# # # game total
# # # first 100 games = 2.6 seconds
# # # 200 = 5.5-5 secondds ish
# # # 300 = 8 seconds
# # # 400 = 11 seconds
# # # 500 = 15 seconds
# # # 600 = 21 seconds
# # # 700 = 26 seconds
# # # 800 = 33 seconds
# # # 900 = 40 seconds
# # # 1000 = 46 seconds



# #with game over function removed:
# # 1000 games = 12 seconds = 1.2 seconds per 100
# # 12.5




#         # could be optimized to not edit memory and make new object each run
#                # action value and q table value 

# # two rewards:
#     # Reward value stored in the q table
#     # the reward value calcuated by snake movement
#         # 4 parts:
#             # 1) check state value. 
#             # 2) check state value of q table
#             # 3) check action value
#             # 4) check action value on the q table




                                            
# # class Qlearning(player):

# #     def __init__(self, agentType=None, averageScore=0, name=None):
# #         super().__init__(agentType="Qlearning", averageScore=averageScore, name=name)

# #         self.Qtable = {}

# #         # Epsilon decay
# #         self.epsilon = 1.0
# #         self.epsilon_min = 0.05
# #         self.epsilon_decay = 0.995

# #         # Q-learning parameters
# #         self.learningRate = 0.1
# #         self.gamma = 0.9

# #     def addStats(self, snake, apple, stepCount, score, direction):
# #         super().addStats(snake, apple, stepCount, score, direction)

# #     class SA_Pair:
# #         def __init__(self, left=0, right=0, straight=0):
# #             self.left = left
# #             self.right = right
# #             self.straight = straight

# #         def argMax(self):
# #             if self.left > self.right and self.left > self.straight:
# #                 return "left"
# #             elif self.right > self.left and self.right > self.straight:
# #                 return "right"
# #             elif self.straight > self.left and self.straight > self.right:
# #                 return "straight"
# #             return "tie"

# #     def GlobalToLocalDir(self, newDirection):
# #         cur = self.directionHistory[-1]

# #         if cur == newDirection:
# #             return "straight"

# #         if cur == (0, 1):
# #             if newDirection == (1, 0):
# #                 return "right"
# #             elif newDirection == (-1, 0):
# #                 return "left"

# #         elif cur == (0, -1):
# #             if newDirection == (-1, 0):
# #                 return "right"
# #             elif newDirection == (1, 0):
# #                 return "left"

# #         elif cur == (1, 0):
# #             if newDirection == (0, -1):
# #                 return "right"
# #             elif newDirection == (0, 1):
# #                 return "left"

# #         elif cur == (-1, 0):
# #             if newDirection == (0, 1):
# #                 return "right"
# #             elif newDirection == (0, -1):
# #                 return "left"

# #         return "straight"

# #     def LocalToGlobalDir(self, newDirection):
# #         cur = self.directionHistory[-1]

# #         if newDirection == "straight":
# #             return cur

# #         if cur == (0, 1):
# #             if newDirection == "right":
# #                 return (1, 0)
# #             elif newDirection == "left":
# #                 return (-1, 0)

# #         elif cur == (0, -1):
# #             if newDirection == "right":
# #                 return (-1, 0)
# #             elif newDirection == "left":
# #                 return (1, 0)

# #         elif cur == (1, 0):
# #             if newDirection == "right":
# #                 return (0, -1)
# #             elif newDirection == "left":
# #                 return (0, 1)

# #         elif cur == (-1, 0):
# #             if newDirection == "right":
# #                 return (0, 1)
# #             elif newDirection == "left":
# #                 return (0, -1)

# #         return cur

# #     def GetStateValue(self, snake):
# #         key = (tuple(snake), tuple(self.appleHistory[-1]), snake[0])

# #         Q_value = self.Qtable.get(key)

# #         if Q_value is None:
# #             self.Qtable[key] = self.__class__.SA_Pair()
# #             Q_value = self.Qtable[key]

# #         return max(Q_value.right, Q_value.left, Q_value.straight)

# #     def GetActionValue(self, snake_copy):
# #         GoLeft = self.LocalToGlobalDir("left")
# #         GoRight = self.LocalToGlobalDir("right")
# #         GoStraight = self.LocalToGlobalDir("straight")

# #         Q_Table_Left = self.GetStateValue(moveSnake(snake_copy, GoLeft))
# #         Q_Table_Right = self.GetStateValue(moveSnake(snake_copy, GoRight))
# #         Q_Table_Straight = self.GetStateValue(moveSnake(snake_copy, GoStraight))

# #         return self.__class__.SA_Pair(
# #             Q_Table_Left,
# #             Q_Table_Right,
# #             Q_Table_Straight
# #         )

# #     def GetNextReward(self, snake_copy):
# #         apple = self.appleHistory[-1]

# #         if hasEaten(snake_copy, apple):
# #             return 10
# #         elif collisionCheck(snake_copy):
# #             return -10

# #         return 0

# #     def getDirection(self):

# #         snake = self.snakeHistory[-1]

# #         Qpi = self.GetStateValue(snake)
# #         actionValue = self.GetActionValue(snake)

# #         R = 0
# #         Direction = None

# #         # Choose whether to explore or exploit
# #         explore = random.random()

# #         Local_direction = actionValue.argMax()

# #         if explore < self.epsilon:

# #             # EXPLORE
# #             god = random.randint(1, 3)

# #             def GetRandom(c=0, choice=None):

# #                 nonlocal R

# #                 g = ((choice + c) % 3) + 1

# #                 if g == 1:
# #                     Direction = self.LocalToGlobalDir("left")
# #                 elif g == 2:
# #                     Direction = self.LocalToGlobalDir("right")
# #                 else:
# #                     Direction = self.LocalToGlobalDir("straight")

# #                 R = self.GetNextReward(moveSnake(snake, Direction))

# #                 if R < 0 and c < 2:
# #                     return GetRandom(c + 1, choice)

# #                 return Direction, R

# #             Direction, R = GetRandom(0, god)

# #         else:

# #             # EXPLOIT
# #             if Local_direction == "tie":
# #                 Direction = super().getDirection()
# #             else:
# #                 Direction = self.LocalToGlobalDir(Local_direction)

# #             R = self.GetNextReward(moveSnake(snake, Direction))

# #         # Q-learning update
# #         Local_direction = self.GlobalToLocalDir(Direction)

# #         key = (tuple(snake), tuple(self.appleHistory[-1]), snake[0])

# #         LearningStep = self.Qtable[key]

# #         old_q = getattr(LearningStep, Local_direction)

# #         next_value = getattr(actionValue, Local_direction)

# #         # Terminal state
# #         if R == -10:
# #             next_value = 0

# #         new_q = old_q + self.learningRate * (
# #             R + self.gamma * next_value - old_q
# #         )

# #         setattr(LearningStep, Local_direction, new_q)

# #         # EPSILON DECAY
# #         self.epsilon = max(
# #             self.epsilon_min,
# #             self.epsilon * self.epsilon_decay
# #         )

# #         return Direction

# #     def gameOver(self):
# #         super().gameOver()






# # import threading
# # import random
# # import pandas as pd
# # import tkinter as tk
# # # import keyboard
# # import time
# # import problems as st


# # # pip3 install plot
# # #pip3 install pandas
# # # pip3 install keyboard
# # # set environment constants


# # import faulthandler

# # faulthandler.dump_traceback_later(10, repeat=True)
# # # set environment constants
# # GRID_SIZE = (50,50)
# # RESOLUTION = (600,600)
# # SQUARE_SIZE = (RESOLUTION[0]/(GRID_SIZE[0]),RESOLUTION[1]/(GRID_SIZE[1])) #body seg size
# # SPEED = 0
# # EPOCHS = 100
# # EPSILON = 1
# # GAMMA = 0
# # #make screen appear
# # SNAKE_COLOR = "#00FF00"
# # FOOD_COLOR = "#FF0000"
# # BG_COLOR = "#000000"
# # gameTotal = 0
# # show = True
# # window = tk.Tk()
# # window.title("Snake Game")
# # window.resizable(False, False)
# # label = tk.Label(window, text=f"Score: {0} game total:{0} ", font=("Consolas", 20))
# # label.pack()
# # canvas = tk.Canvas(window, bg=BG_COLOR, height=RESOLUTION[1], width=RESOLUTION[0])
# # canvas.pack()
# # canvas_rects = {}
# # apple_rect_id = None
# # show = False



# # # window.update()
# # reset = False # tells game to reset in the game loop. 
# # #game controller (stores current vars agent stores curr + past vars)


# # snake = [(GRID_SIZE[0]/2, GRID_SIZE[1]/2)]
# # tail = snake[-1]
# # apple = ()
# # score = 0
# # direction = (0,1)
# # gamesPlayed = 0

# # #extra statistics for the snake
# # agent = st.Qlearning()#make player object

# # #reset environment/restart game vars(locks)
# # state = False
# # gameOver = False





# # #takes keyboard inputa and moves the snake
# # def getDirection(event):
# #     global direction, agent
# #     if(direction == "up"):
# #         if event.keysym == "Left" and direction != (1, 0):
# #             direction = (-1, 0)
# #         elif event.keysym == "Right" and direction != (-1, 0):
# #             direction = (1, 0)
# #         elif event.keysym == "Up" and direction != (0, 1):
# #             direction = (0, -1)
# #         elif event.keysym == "Down" and direction != (0, -1):
# #             direction = (0, 1)
        
# #     direction = agent.getDirection()
# #     return direction

# # #modes the snake in most recent direction
# # def moveSnake(snake_clone, dir_clone):
# #     global snake, direction, tail


# #     head = snake[0]
# #     tail = snake[-1]
# #     snake.pop()
# #     snake.insert(0, (head[0]+direction[0], head[1]+direction[1]))
# #     # if(show):
# #         # renderSnake(snake[0][0],snake[0][1], False)

        
# #     return snake

    

# # #this function checks for collisions which would end the game  
# # def collisionCheck(snake_clone):
# #     global gameTotal
# #     global snake
# #     if(snake_clone == None):
# #         snake_clone = snake
# #     collision = False
# #     for index, x in enumerate(snake_clone):
# #         if index != 0:
# #             if snake_clone[0] == x:
# #                 collision = True
# #     if snake_clone[0][0] < 0 or snake_clone[0][0] >= GRID_SIZE[0] or snake_clone[0][1] < 0 or snake_clone[0][1] >= GRID_SIZE[1]:
# #         collision = True
# #     if collision == True:
# #         gameTotal = gameTotal+1
# #         print("game over", gameTotal)
# #     elif len(snake) == GRID_SIZE[0]*GRID_SIZE[1]:
# #         gameTotal = gameTotal+1
# #         collision = True
# #         print("You won", gameTotal)
    
    
# #     return collision
            
# # #generates a new apple            
# # def makeApple():
# #     global apple
# #     while True:
# #         apple = (random.randint(0, GRID_SIZE[0]-1), random.randint(0, GRID_SIZE[1]-1))
# #         if apple not in snake:
# #             break
# #     agent.AppleList.append(apple)
# #     # if(len(snake) == GRID_SIZE[0]**2):






# # #has eaten an apple and gets score
# # def hasEaten(snake_copy):
# #     global snake, apple, tail, score, stepCount, gameOver
# #     if snake_copy == None:
# #         if snake[0] == apple:
# #             snake.append(tail)
# #             # renderSnake(tail[0], tail[1], False)
# #             if len(snake) == GRID_SIZE[0]*GRID_SIZE[1]:
# #                 print("you won")

# #                 gameOver = True  # ← ends the game
# #                 return stepCount, score  # ← stops hasEaten
# #             else:
# #                 makeApple()
# #                 score = score+10 
# #                 stepCount = 0
# #         else:
# #             stepCount = stepCount+1
# #             # renderSnake(tail[0],tail[1], True)
# #         return stepCount, score
# #     else:
# #         if snake_copy[0] == apple:
# #             return True
# #         else:
# #             return False
            

# # #initialize to starting state
# # def start():
# #     global tail, snake, apple, score, direction, plot, stepCount, reset


# #     # canvas.delete("all")
# #     # window.update()
# #     snake.append((GRID_SIZE[0]/2, GRID_SIZE[1]/2))
# #     while(len(snake) != 0):
# #         snake.pop()
# #     snake.append((GRID_SIZE[0]/2, GRID_SIZE[1]/2))
# #     tail = snake[-1]
# #     score = 0
# #     direction = (0,1)
# #     makeApple()
# #     agent.addStats(snake, apple, stepCount, score, direction)
# #     snake = [(GRID_SIZE[0] / 2, GRID_SIZE[1] / 2)]
# #     tail = snake[-1]
# #     score = 0
# #     direction = (0, 1)
# #     stepCount = 0
# #     reset = False # when start game is presssed finishes reset. 


    
# #     # plot = agent.gameOver() #returns the plot object so that the gui doesn't have a null object for the plot. might break stuff?


# # def run(first):
# #     global state, x, y, snake, apple, score, gameOver, direction, stepCount, plot, reset
# #     if(first):
# #         start()
# #         first = False

# #     if not reset:
# #         if(state == False):
# #             moveSnake(None, None)
# #             stepCount, score = hasEaten(None)
# #             gameOver = collisionCheck(None)
# #             state = True
# #         if state == True:
# #             state = False
# #         agent.addStats(snake, apple, stepCount, score, direction)

# #         while gameOver == True:
# #             if(gameTotal < EPOCHS):
# #                 agent.gameOver()
# #                 start()
# #                 gameOver = False
# #             break

# #     if gameTotal < EPOCHS:
# #         window.after(SPEED, lambda: run(False))
    
# # #resets training and everything back to its original state. 
# # def reset():
# #     global GRID_SIZE, RESOLUTION, SQUARE_SIZE, SPEED, reset, score, direction, gamesPlayed, gameTotal, show, window, label, canvas, snake, tail, apple
# #     # GRID_SIZE = (50,50)
# #     # RESOLUTION = (600,600)
# #     # SQUARE_SIZE = (RESOLUTION[0]/(GRID_SIZE[0]),RESOLUTION[1]/(GRID_SIZE[1])) #body seg size
# #     SPEED = 100 
# #     gameTotal = 0
# #     score = 0
# #     # # while(len(snake) != 0):
# #     # #     snake.pop()
# #     # # snake = [(GRID_SIZE[0]/2, GRID_SIZE[1]/2)]
# #     # # canvas.pack()
# #     # # window.update()

# #     # #game controller (stores current vars agent stores curr + past vars)
# #     # # tail = snake[-1]
# #     # # apple = ()
# #     # # direction = (0,1)
# #     # score = 0
# #     # gamesPlayed = 0
# #     reset = True
# #     agent.resetPlayer() #this was a big redundancy headache i neeed to fix



# # stepCount = 0




# # #render the snake. Will be replaced with render every 1000 turns
# # # def renderSnake(x,y, remove):
    
# # #     global  color, canvas_rects, apple_rect_id, apple

# # #     if apple_rect_id is not None:
# # #         canvas.delete(apple_rect_id)
# # #     pixel_x = SQUARE_SIZE[0] * apple[0]
# # #     pixel_y = SQUARE_SIZE[1] * apple[1]
# # #     apple_rect_id = canvas.create_rectangle(
# # #         pixel_x, pixel_y,
# # #         pixel_x + SQUARE_SIZE[0], pixel_y + SQUARE_SIZE[1],
# # #         fill=FOOD_COLOR
# # #     )
# # #     pixel_x = SQUARE_SIZE[0] * x
# # #     pixel_y = SQUARE_SIZE[1] * y

# # #     if not remove:
# # #         rect_id = canvas.create_rectangle(
# # #             pixel_x,
# # #             pixel_y,
# # #             pixel_x + SQUARE_SIZE[0],
# # #             pixel_y + SQUARE_SIZE[1],
# # #             fill=SNAKE_COLOR
# # #         )
# # #         canvas_rects[(x, y)] = rect_id
# # #         # canvas.create_rectangle(
# # #         #     pixel_x,
# # #         #     pixel_y,
# # #         #     pixel_x + SQUARE_SIZE[0],
# # #         #     pixel_y + SQUARE_SIZE[1],
# # #         #     fill=SNAKE_COLOR
# # #         # )
# # #     else:
# # #         # pygame.draw.rect(surface, (0,0,0), rect)
# # #         rect_id = canvas_rects.pop((x, y), None)
# # #         canvas.create_rectangle(
# # #             pixel_x,
# # #             pixel_y,
# # #             pixel_x + SQUARE_SIZE[0],
# # #             pixel_y + SQUARE_SIZE[1],
# # #             fill=BG_COLOR,
# # #             outline=BG_COLOR
# # #         )
# # #         if rect_id is not None:
# # #             canvas.delete(rect_id)

# # # window.mainloop()








# 0)
# is a tie
# getting greedy direction
# snake cop dir:  (1, 0) unmoved head:  (2.0, 0.0)
# moved dir snake (1, 0) moved head:  (2.0, -1.0)
# is a tie
# getting greedy direction
# snake cop dir:  (0, 1) unmoved head:  (3.0, 0.0)
# moved dir snake (0, 1) moved head:  (4.0, 0.0)
# is a tie
# getting greedy direction
# snake cop dir:  (0, 1) unmoved head:  (3.0, 1.0)
# moved dir snake (0, 1) moved head:  (3.0, 2.0)
# is a tie
# getting greedy direction
# snake cop dir:  (0, 1) unmoved head:  (3.0, 2.0)
# moved dir snake (0, 1) moved head:  (3.0, 3.0)
# is a tie
# getting greedy direction
# snake cop dir:  (-1, 0) unmoved head:  (3.0, 3.0)
# moved dir snake (-1, 0) moved head:  (3.0, 4.0)
# is a tie
# getting greedy direction
# snake cop dir:  (0, -1) unmoved head:  (2.0, 3.0)
# moved dir snake (-1, 0) moved head:  (1.0, 3.0)
# is a tie
# getting greedy direction
# snake cop dir:  (-1, 0) unmoved head:  (2.0, 2.0)
# moved dir snake (-1, 0) moved head:  (2.0, 1.0)
# is a tie
# getting greedy direction
# snake cop dir:  (-1, 0) unmoved head:  (1.0, 2.0)
# moved dir snake (0, 1) moved head:  (0.0, 2.0)
# is a tie
# getting greedy direction
# snake cop dir:  (0, 1) unmoved head:  (0.0, 2.0)
# moved dir snake (0, 1) moved head:  (-1.0, 2.0)
# is a tie
# getting greedy direction
# snake cop dir:  (1, 0) unmoved head:  (0.0, 3.0)
# moved dir snake (1, 0) moved head:  (0.0, 4.0)
# is a tie
# no safe directions
# getting greedy direction
# snake cop dir:  (1, 0) unmoved head:  (1.0, 3.0)
# moved dir snake (0, 1) moved head:  (2.0, 3.0)
# game over 98
# final score 90 (2.0, 3.0)


# print out of snake positions for the last game:
# 1.0 3.0
# 2.0 3.0
# 3.0 3.0
# 2.0 2.0
# 2.0 2.0
# 1.0 2.0
# 0.0 2.0
# 0.0 3.0
# 1.0 3.0
# 2.0 3.0
# 3.0 3.0
 



# is a tie
# getting greedy direction
# snake cop dir:  (-1, 0) unmoved head:  (2.0, 2.0)
# moved dir snake (-1, 0) moved head:  (2.0, 3.0)
# is a tie
# getting greedy direction
# snake cop dir:  (-1, 0) unmoved head:  (1.0, 2.0)
# moved dir snake (0, -1) moved head:  (0.0, 2.0)
# is a tie
# getting greedy direction
# snake cop dir:  (0, 1) unmoved head:  (0.0, 2.0)
# moved dir snake (0, -1) moved head:  (-1.0, 2.0)
# is a tie
# getting greedy direction
# snake cop dir:  (1, 0) unmoved head:  (0.0, 3.0)
# moved dir snake (1, 0) moved head:  (0.0, 4.0)
# is a tie
# getting greedy direction
# snake cop dir:  (1, 0) unmoved head:  (1.0, 3.0)
# moved dir snake (0, -1) moved head:  (2.0, 3.0)
# is a tie
# getting greedy direction
# snake cop dir:  (1, 0) unmoved head:  (2.0, 3.0)
# moved dir snake (0, -1) moved head:  (3.0, 3.0)
# not tie
# getting greedy direction
# snake cop dir:  (0, 1) unmoved head:  (3.0, 3.0)
# moved dir snake (0, -1) moved head:  (4.0, 3.0)
# game over 99
# final score 0 (3.0, 4.0)





#  (-1, 0) greedy:  (-1, 0)
# Qlearn moved loc (-1, 0) moved head:  (2.0, 3.0)
# greedy moved loc (-1, 0) moved head:  (3.0, 4.0)


# not tie  13.194900000000002 right 0 left 0.0 straight
# getting greedy direction
# snake cop dir:  (0, 1) unmoved head:  (2.0, 3.0)
# non greedy (0, 1) greedy:  (0, -1)
# Qlearn moved loc (0, 1) moved head:  (2.0, 4.0)
# greedy moved loc (0, -1) moved head:  (1.0, 3.0)
# game over 96
# final score 0 (2.0, 4.0)




# not tie  10.865672100000001 straight 7.128967464810002 left 0.0 right
# getting greedy direction
# snake cop dir:  (0, 1) unmoved head:  (1.0, 3.0)
# non greedy (0, 1) greedy:  (1, 0) straight
# Qlearn moved loc (0, 1) moved head:  (1.0, 4.0) straight
# greedy moved loc (1, 0) moved head:  (1.0, 4.0) (1, 0)
# game over 98
# final score 0 (1.0, 4.0)

# move left due to left being greatest value in the q table.
# not tie 6.561 left 0 right -10.000000000000002 straight
# getting greedy direction
#                 #left
# snake cop dir:  (-1, 0) unmoved head:  (0.0, 2.0)
# non greedy (-1, 0) greedy:  (1, 0) 

# Qlearn moved loc (-1, 0) moved head:  (-1.0, 2.0) left
# greedy moved loc (1, 0) moved head:  (0.0, 3.0) right
# game over 99
# final score 0 (-1.0, 2.0)



