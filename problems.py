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

import random
root = tk.Tk()

# set environment constants
GRID_SIZE = (4,4)
RESOLUTION = (600,600)
SQUARE_SIZE = (RESOLUTION[0]/(GRID_SIZE[0]),RESOLUTION[1]/(GRID_SIZE[1])) #body seg size
SPEED = 100
EPOCHS = 100
EPSILON = 0.1
GAMMA = 0.9



#copies snake and moves a copy off it and returns a copy
# this is used to check for cuture rewards. 
def moveSnake(snake_clone1, dir_clone1):
        snake_clone = snake_clone1.copy()
        dir_clone = dir_clone1

        head = snake_clone[0]
        tail = snake_clone[-1]
        tail = snake_clone[-1]
        snake_clone.pop()
        snake_clone.insert(0, (head[0]+dir_clone[0], head[1]+dir_clone[1]))
        return snake_clone


#checks temp copy of future snake position for collisions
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


#moves temp copies of snake to check future score
def hasEaten(snake_copy, apple):
    if snake_copy[0] == apple:
        return True
    else:
        return False
    
    # 200 at 5000 400 max 10k

# Player base class -- uses greedy distance heuristic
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

        #plot related things -- old code im not testing the effect of removing 
        self.fig, self.ax = plt.subplots(figsize=(3, 2), dpi=80)
        (self.line,) = self.ax.plot([], [], label="Score")

        # 3. Setup static labels once
        self.ax.set_title("Score")
        self.ax.set_xlabel("Game")
        self.ax.set_ylabel("Score")
        self.norm = "l1"
        # plt.show(block=False)

    # adds the stats to the history of the game which is appended to the game hisotry table later. 
    def addStats(self, snake, apple, stepCount, score, direction):
        # global df, snakeHistory, appleHistory, stepsSinceLastApple, score, stepCount, directionHistory, direction, snake, apple 
        self.snakeHistory.append(list(snake))#cnanged from ai snake to list(snake)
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

    # returns the distance of the snaek in l1, l2, and l2 norm
    def getDistance(self,direction):
        apple = self.appleHistory[-1]
        snake = self.snakeHistory[-1][0]        
        snake = (snake[0]+direction[0], snake[1]+direction[1])
        if self.norm == "L1":
            return abs(abs(snake[0] - apple[0]) +  abs(snake[1] - apple[1]))
        elif self.norm == "L2":
            return abs(abs(snake[0]-apple[0])**2 + abs(snake[1]-apple[1])**2)
        else:
            return max(abs(snake[0] - apple[0]), abs(snake[1] - apple[1]))

    # returns the direction the snake will move in to the algorithms.py class. 
    def getDirection(self):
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

        
        min = 99999999999999 #set man to start at infinity
        for x,y in zip(options, directionList):
            if min> x:
                min = x
                direction = y
        if(len(options) == 0):
            return (0,1)
        return direction


    # game over function with old make plot logic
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


# this class controlls Q-learning 
class Qlearning(player):
    # Reward (R ):                    R(x) = + or - 10 based on distance   --done
    # State Value (V):                V(s) = max Q(s,a)  --done
    # Action Value (Q):               Q(s,a) = E[R + γV(s')]      --done
    # Q-Learning Update Equation:     Q(s,a) = Q(s,a) + α[R + γ  V(s) - Q(s,a)]

    def __init__(self, agentType=None, averageScore=0, name=None):
        super().__init__(agentType="Qlearning", averageScore=averageScore, name=name)
        self.type = "Qlearning"
        # Add any custom attributes you need here (e.g., tables, hyperparameters)            
        self.Qtable = {} #makes a dictionary to store the q values
        # modified to work with q table

    # add stats adds the stats of current move to memory. 
    def addStats(self, snake, apple, stepCount, score, direction):
        super().addStats(snake, apple, stepCount, score, direction)

    # SA pair objects put in a list to store value of left, right, and straight move. 
    class SA_Pair:            
        def __init__(self, left,right,straight):
            #Values of actions 
            self.left = left
            self.right = right
            self.straight = straight

        # returns the max q value on the SA pair.  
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
    def GetStateValue(self, snake, Local_direction=None):#--done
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
    
    #modified getDirection from super complex but works 100% of the time and lacks bug
    def GetSafeMoves(self, snake = None):
        if not self.snakeHistory or not self.snakeHistory[-1]:
            return (0, 1)
        if(snake == None):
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

    # snake explores in safe directions only. 
    def explore(self, snake):
            Local_moves_allowed = self.GetSafeMoves(snake)
            choice = None
            if (len(Local_moves_allowed) == 0):
                choice = "straight"
            else:
                choice = random.choice(Local_moves_allowed) #stores local direction list in getSafeMoves

            return  self.LocalToGlobalDir(choice), self.GetNextReward(moveSnake(snake, self.LocalToGlobalDir(choice)))

    # returns the action value  -- Q(s,a) = E[R + γV(s')]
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

    # calculates the reward after snake copy is moved. 
    def GetNextReward(self,snake_copy):
        apple = self.appleHistory[-1] #get current apple location
        if hasEaten(snake_copy, apple):    #eats
            return 10
        elif collisionCheck(snake_copy): #death
            return -10
        else:
            return 0                #doesn't eat or die
           
    #  Q(s,a) = Q(s,a) + α[vpi(s) - Q(s,a)]
    # returns the direction that the snake is going to move in to algorithms.py
    def getDirection(self):
        #taask list:
        # 1. simplify the living shit out fo this algroithm
        # 2. add a second q table to make it double q learning

        # move the snake
        # calculate reward
        # add to the q table

        
        # Guard: return default direction if history is empty (first tick) -- ai added this guard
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

            #calculate total reward
            R = self.GetNextReward(moveSnake(snake,Direction))

        # Local_direction -> (left right or straight) (for next move)
        Local_direction = self.GlobalToLocalDir(Direction)

        # Qpi = Qpi + learningRate * (R + gama * Vprime - Qpi)
        actionValue = self.GetActionValue(snake) #this is next value
        Qpi = self.GetStateValue(snake, Local_direction)  ##populate q table + returns value of state in chosen direction (left right straight)



        #update the Qtable in direction chosen
        if Local_direction == "right":
            self.Qtable[state_key].right = Qpi + 1 * (R + GAMMA * actionValue.right - Qpi)
        elif Local_direction == "left":
            self.Qtable[state_key].left = Qpi + 1 * (R + GAMMA * actionValue.left - Qpi)
        elif Local_direction == "straight":
            self.Qtable[state_key].straight = Qpi+ 1 * (R + GAMMA * actionValue.straight - Qpi)
        return Direction

    # end of game reset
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

        self.Qtable = {} #makes a dictionary to store the q values
        
        self.keyList = [] #this will store the key for all of the huristics on one key table rather than many
        self.huristicWeightList = [] # stores the weight of each huristic in the reward function
        self.canidateWeightList = []
        self.HeadToTailDistance = []

        self.weightUpdate = False
        self.weightUpdateGameTotal = 100
        self.weightUpdateCounter = 0
        self.currentWeightScoreAvg = 0
        self.canidateWeightScoreAvg = 0
        self.weightsTested = 0


    # gets the distance from head to tail. 
    # Might not change norm due to case issue I havent double checked. 
    def GetHeadToTailDistance(self,snake):      
        head = snake[0]
        tail = snake[-1]

        if self.norm == "L1":
            return abs(abs(head[0] - tail[0]) +  abs(head[1] - tail[1]))
        elif self.norm == "L2":
            return abs(abs(head[0]-tail[0])**2 + abs(head[1]-tail[1])**2)
        else:
            return max(abs(head[0] - tail[0]), abs(head[1] - tail[1]))

    #added head to tail distance    
    def addStats(self, snake, apple, stepCount, score, direction):
        super().addStats(snake, apple, stepCount, score, direction)
        self.HeadToTailDistance.append(self.GetHeadToTailDistance(snake))




            #data structure that stores values needed
    
    # stores state action pairs -- value of left right and straight move
    class SA_Pair:     
        def __init__(self, left,right,straight):
            #Values of actions 
            self.left = left
            self.right = right
            self.straight = straight


    # This picks the direction that has the highest Q-value and returns it
    def argMaxList(self, safeMoves, huristicWeightList):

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
            
            # make sure the weights are populated with values 
            if len(self.huristicWeightList) == 0:
                for i in range(len(self.keyList)):
                    self.huristicWeightList.append(1/len(self.keyList))#make every huristic weighted evenly at start
                    huristicWeightList.append(1/len(self.keyList))#make every huristic weighted evenly at start
                
            # make sa pair to store direction total
            Q_total = self.__class__.SA_Pair(0,0,0)

            # get the weighted total for each direction
            for w, key, in zip(huristicWeightList, self.keyList):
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
        keyList = self.GetKeyList(snake)
        for key in keyList:
            Q_value = self.Qtable.get(key)

            #if it is a new state, (None) and populate Q table
            if(Q_value == None):
                self.Qtable[key] =  self.__class__.SA_Pair(0,0,0)
                Q_value = self.Qtable.get(key) #
            if(Local_direction == None):
                Q_value_list.append(max(Q_value.right, Q_value.left, Q_value.straight))
            else:
                if(Local_direction == "straight"):
                    Q_value_list.append(Q_value.straight)
                if(Local_direction == "right"):
                    Q_value_list.append(Q_value.right)
                if(Local_direction == "left"):
                    Q_value_list.append(Q_value.left)
        return Q_value_list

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

    # Picks random and safe move available or straight if none are available. 
    def explore(self, snake):
            print("exploring")
            safe_move_list = self.GetSafeMoves()
            if(len(safe_move_list)) == 0:
                local_direction = "straight"
            else:
                local_direction = random.choice(safe_move_list)

            Direction = self.LocalToGlobalDir(local_direction)
            R = self.GetNextReward(moveSnake(snake, Direction)) #move snake in decided direction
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

        for left, right, straight in zip(Q_Table_Left, Q_Table_Right, Q_Table_Straight):
            ActionValueList.append(self.__class__.SA_Pair(left,right,straight))
        return ActionValueList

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
    

    # prompt i used for algorithms I guess or maybe just while planning?
    # New algorithm plan:
        # 1. make it so that the huristic is put on a huristicList and then keyed acordeingly. 
        # 2. after htat , what you need to do is add huristicKeyList to the getStateValue funciton
        # 3. lastly, what is fix the update rule
                # goal: 1 table many keys :) -> much simpler code. 
        # 4. make a load balancer function using the baysian approach. 


    #get all keys for this time step -- I coded this 
    def GetKeyList(self, snake):
        keyList = []        
        keyList.append((tuple(snake), tuple(self.appleHistory[-1]), snake[0]))        #snake body position
        keyList.append((self.GetHeadToTailDistance(snake), self.scoreHistory[-1]))  #head to tail distance
        return keyList

    def getTestWeights(self):
        """
        Generate a candidate weight combination by transferring
        a small amount of weight from one heuristic to another.

        All weights remain nonnegative and sum to 1.
        AI generated this function -- I did not code this  
        """

        current_weights = self.huristicWeightList.copy()

        if len(current_weights) < 2:
            return current_weights.copy()

        candidate = current_weights.copy()

        # Select a heuristic to lose weight
        donors = [i for i, w in enumerate(candidate) if w > 0]

        if not donors:
            return current_weights.copy()

        donor = random.choice(donors)

        # Select a different heuristic to gain weight
        receivers = [i for i in range(len(candidate)) if i != donor]
        receiver = random.choice(receivers)

        # Decide how much weight to transfer
        adjustment = random.uniform(0.05, 0.15)

        # Never transfer more weight than the donor possesses
        adjustment = min(adjustment, candidate[donor])

        candidate[donor] -= adjustment
        candidate[receiver] += adjustment

        self.canidateWeightList = candidate
        return self.canidateWeightList

    # def setNextWeights(self):
    #     #this function is supposed to take the average score of the canidate weights and the actual weights and test them
    #     return self.huristicWeightList
    def setNextWeights(self):
        """
        AI geneerated function -- Prompt I used to generate this function:
        I pasted in the codebase for extra context. 
        --Complete function below 
    # def setNextWeights(self):
    #     #this function is supposed to take the average score of the canidate weights and the actual weights and test them
    #     return self.huristicWeightList
        --end of prompt
        """
        if self.canidateWeightScoreAvg > self.currentWeightScoreAvg:
            return self.canidateWeightList.copy()

        else:
            return self.huristicWeightList.copy()
    
    
    # version 3
    def getDirection(self):
        #task list:
        # 1. simplify the living shit out fo this algroithm
        # 2. add a second q table to make it double q learning
        # if(self.stepCount == 0):

        # Guard: return default direction if history is empty (first tick)
        if not self.snakeHistory or not self.snakeHistory[-1] or not self.directionHistory:
            raise RuntimeError("getDirection called with empty history in qlearning if goes off remove this line from q learning or investigate")
            return (0, 1)


        #set params needed
        R = 0
        snake = self.snakeHistory[-1]
        
        if(len(self.keyList) != 0):
            self.keyList.clear() #remove old keys                                          #this stores the 
        self.keyList = self.GetKeyList(snake) #(tuple(snake), tuple(self.appleHistory[-1]), snake[0])



        self.GetStateValue(snake)  ##populate q table + returns value of state in chosen direction (left right or straight)



        #initialize weigths to all the same value summing to 1 for first itteration
        if len(self.huristicWeightList) == 0:
            for i in range(len(self.keyList)):
                self.huristicWeightList.append(1/len(self.keyList))#make every huristic weighted evenly at start

        weightList = None
        

        if not self.weightUpdate: #this var is set in gameOver
            weightList = self.huristicWeightList          
        elif self.weightsTested == 0:     
            weightList = self.huristicWeightList
        else:
            if len(self.canidateWeightList) == 0:
                self.getTestWeights()
            weightList = self.canidateWeightList

            
        Local_direction = self.argMaxList(self.GetSafeMoves(), weightList)


        # move the snake -- explore or exploit returns direction chosen
        explore = random.randint(0,100)/100
        if(explore < EPSILON):                              # explore
            #get exploratory direction + new reward
            # Local_direction = Direction
            Direction, R = self.explore(snake)
            Local_direction = self.GlobalToLocalDir(Direction)
        else:                                               #exploit
            Direction = self.LocalToGlobalDir(Local_direction)

            #calculate total reward
            R = self.GetNextReward(moveSnake(snake,Direction))

            # Local_direction -> (left right or straight) (for next move)
            Local_direction = self.GlobalToLocalDir(Direction)

        #choose to update weights or the epochs
        if not self.weightUpdate:
            actionValueList = self.GetActionValue(snake)
            QpiList = self.GetStateValue(snake, Local_direction)

            for actionValue, Qpi, state_key in zip(actionValueList, QpiList, self.keyList):
                if Local_direction == "right":
                    self.Qtable[state_key].right = Qpi + 1 * (R + GAMMA * actionValue.right - Qpi)
                elif Local_direction == "left":
                    self.Qtable[state_key].left = Qpi + 1 * (R + GAMMA * actionValue.left - Qpi)
                elif Local_direction == "straight":
                    self.Qtable[state_key].straight = Qpi + 1 * (R + GAMMA * actionValue.straight - Qpi)
        return Direction


    #game over with weight adjustment algorithm update rules put in here
    def gameOver(self):
        episode_score = self.scoreHistory[-1] if self.scoreHistory else 0

        # Add any end-of-game updates here (optional)
        super().gameOver()  # Keeps parent's score logging and resetPlayer()

        # update weight phase
        if (not self.weightUpdate and self.gameTotal > 0 and self.gameTotal % 100 == 0):
            self.weightUpdate = True
            self.weightUpdateCounter = 0
            self.weightsTested = 0
        elif self.weightUpdate: #not in weight update phase

            #calculate the canidate and current weight scores
            self.weightUpdateCounter += 1
            if self.weightsTested == 0:
                self.currentWeightScoreAvg += episode_score
            elif self.weightsTested == 1:
                self.canidateWeightScoreAvg += episode_score



            if self.weightUpdateCounter < self.weightUpdateGameTotal:
                return

            self.weightUpdateCounter = 0
            if self.weightsTested == 0:
                self.weightsTested = 1
            else: 
                #set the weights to 0
                self.currentWeightScoreAvg = self.currentWeightScoreAvg / self.weightUpdateGameTotal
                self.canidateWeightScoreAvg = self.canidateWeightScoreAvg / self.weightUpdateGameTotal

                self.huristicWeightList = self.setNextWeights()
                self.canidateWeightList = []

                #reset the weights to 0
                self.currentWeightScoreAvg = 0
                self.canidateWeightScoreAvg = 0
                self.weightUpdate = False
                self.weightsTested = 0


# 20 sewcs second 2000
