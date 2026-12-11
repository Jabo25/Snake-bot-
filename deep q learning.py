
class DeepQLearning(player):

    # Reward (R ):                    R(x) = + or - 10 based on distance   --done
    # State Value (V):                V(s) = max Q(s,a)  --done
    # Action Value (Q):               Q(s,a) = E[R + γV(s')]      --done
    # Q-Learning Update Equation:     Q(s,a) = Q(s,a) + α[R + γ  V(s) - Q(s,a)]


    def __init__(self, agentType=None, averageScore=0, name=None):
        super().__init__(agentType="Qlearning", averageScore=averageScore, name=name)
        # Add any custom attributes you need here (e.g., tables, hyperparameters)            

        # NEW KEY PAIR CODE: dictionary_capitals['State'] = 'SA pair'
        self.actionTable = {} #makes a dictionary to store the q values
        # modified to work with q table
    def addStats(self, snake, apple, stepCount, score, direction):
        # super().addStats(snake, apple, stepCount, score, direction)
        super().addStats(snake, apple, stepCount, score, direction)




    def makeNetwork(self):

        # Network defined by the Deepmind paper
        return keras.Sequential(
            [
                layers.Lambda(
                    lambda tensor: keras.ops.transpose(tensor, [0, 2, 3, 1]),
                    output_shape=(84, 84, 4),
                    input_shape=(4, 84, 84),
                ),
                # Convolutions on the frames on the screen
                layers.Conv2D(32, 8, strides=4, activation="relu", input_shape=(4, 84, 84)),
                layers.Conv2D(64, 4, strides=2, activation="relu"),
                layers.Conv2D(64, 3, strides=1, activation="relu"),
                layers.Flatten(),
                layers.Dense(512, activation="relu"),
                layers.Dense(num_actions, activation="linear"),
            ]
        )
    #data structure that stores values needed
    class SA_Pair:
            
        def __init__(self, left,right,straight):
            #Values of actions 
            self.left = left
            self.right = right
            self.straight = straight
        def GetMaxDirection(self):
            if self.left > self.right and self.left > self.straight:
                return "left"
            elif self.right > self.left and self.right > self.straight:
                return "right"
            elif self.straight > self.left and self.straight > self.right:
                return "straight"
            else:

                max_value = max(self.left, self.right, self.straight)
                tied_directions = []

                if self.left == max_value:
                    tied_directions.append("left")
                if self.right == max_value:
                    tied_directions.append("right")
                if self.straight == max_value:
                    tied_directions.append("straight")
                        # Handle ties
                return random.choice(tied_directions)                                                             

    
    # tells the agent if direction is left right or straight
    def GlobalToLocalDir(self, newDirection):
        if not self.directionHistory:
            return "straight"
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


    def LocalToGlobalDir(self, newDirection):
        cur = self.directionHistory[-1]
        if "straight" == newDirection:
            return cur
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
    def GetStateValue(self, snake):#--done

        #get the Q value 
        Q_value = self.actionTable.get((tuple(snake), tuple(self.appleHistory[-1]), snake[0]))

        #if it is a new state, (None) and populate Q table
        if(Q_value == None):
            self.actionTable[(tuple(snake), tuple(self.appleHistory[-1]), snake[0])] =  self.__class__.SA_Pair(0,0,0)
            Q_value = self.actionTable.get((tuple(snake), tuple(self.appleHistory[-1]), snake[0])) #

        #return the max value 
        return max(Q_value.right, Q_value.left, Q_value.straight) 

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
        # Write your own decision logic here
        # You still have access to self.snakeHistory, self.appleHistory, etc.
        # gama done in function
        snake = self.snakeHistory[-1]
        left, right, straight = 0, 0, 0

        # reward + future reward
        Qpi = self.GetStateValue(snake) #this is old_q
        actionValue = self.GetActionValue(snake) #this is next value

        learningRate = 0.1
        gama = 0.9

        R = 0
        explore = random.randint(0,100)
        decision = None
        # DirectionString = actionValue.GetMaxDirection()
        if not self.directionHistory:
            return (0, 1)
        if not self.snakeHistory or not self.snakeHistory[-1]:
            return (0, 1)
        if self.appleHistory:
            state_key = (tuple(snake), tuple(self.appleHistory[-1]), snake[0])
        else:
            state_key = (tuple(snake), (0, 0), snake[0])
        if state_key not in self.actionTable:
            return (0, 1)
        DirectionString = self.actionTable[state_key].GetMaxDirection()



        #  Qpi + alpha * (R + gama * Qprime-Qpi)

        # move the snake
        # calculate reward
        # add to the q table

        # move the snake
        if(explore < 10):                              # explore
            god = random.randint(1,3)
            counter = 0
            def GetRandom(counter=0, choice=None):
                R = 0
                god = ((choice+counter) % 3)+1
                if god == 1:
                    decision = self.LocalToGlobalDir("left")
                elif god == 2:
                    decision = self.LocalToGlobalDir("right")
                elif god == 3:
                    decision = self.LocalToGlobalDir("straight")
                R = self.GetNextReward(moveSnake(snake, decision)) #move snake in decided direction
                #try every other number combo
                if R < 0 and counter <= 4:
                    return GetRandom(counter+1, choice)
                return decision, R
            decision, R = GetRandom(counter,god)

        else: #exploit
            #calculate the reward -- we already know the direction, so one calculation

            if(DirectionString == "tie"):                                 #create tie breaker
                decision = super().getDirection()
            else:
                decision = self.LocalToGlobalDir(DirectionString)        #no tie breaker needed
            
            #calgculate total reward
            R = self.GetNextReward(moveSnake(snake,decision))

        #edit GlobalToLocal of the decision
        #last step: calculate reward and step for the new state being edited

        # move the snake 
        # get the rewaard
        
        # Q(S,A)←Q(S,A)+α(R+γQ(S′,A′)−Q(S,A))
        # get the td loss


        # old_q = selected_action_value
        # next_value = 0 if game_over else max(next_state_action_values)
        # new_q = old_q + alpha * (reward + gamma * next_value - old_q)




        # DecisionString = self.GlobalToLocalDir(decision)
        # key = (tuple(snake), tuple(self.appleHistory[-1]), snake[0])
        # LearningStep = self.actionTable[key]

        # old_q = getattr(LearningStep, DecisionString)
        # next_value = getattr(actionValue, DecisionString)

        # if R == -10:  # collision ends the episode
        #     next_value = 0

        # new_q = old_q + learningRate * (R + gama * next_value - old_q)
        # setattr(LearningStep, DecisionString, new_q)

        DecisionString = self.GlobalToLocalDir(decision)
        Vprime = max(actionValue.left, actionValue.right, actionValue.straight)
        Qpi = Qpi + learningRate*(R+gama*Vprime-Qpi)
        #this solution might ignore the action value of the exploration step but does calcualte the reward for this step
        # actionTable.get()
        LearningStep = self.actionTable.get((tuple(snake), tuple(self.appleHistory[-1]), snake[0]))
        if(DecisionString == "right"):
            LearningStep.right = Qpi
        elif(DecisionString == "left"):
            LearningStep.left = Qpi
        elif(DecisionString == "straight"):
            LearningStep.straight = Qpi
        else:
            raise RuntimeError("there is a major error on  get direction in Qlearning", DecisionString)
        
        #set value to learned value 
        self.actionTable[(tuple(snake), tuple(self.appleHistory[-1]), snake[0])] = LearningStep
        
        return decision


        

        # update the action value
        # if(DirectionString == "left"):
        #     left =  Qpi + learningRate*(R + gama*Qprime.left - Qpi)
        #     right = Qprime.right
        #     straight = Qprime.straight
        # elif(DirectionString == "right"):
        #     left =  Qprime.left
        #     right = Qpi + learningRate*(R + gama*Qprime.right - Qpi)
        #     straight = Qprime.straight
        # elif DirectionString == "straight":
        #     right = Qprime.right
        #     left =  Qprime.left
        #     straight = Qpi + learningRate*(R + gama*Qprime.straight - Qpi)

        
        # reward = self.__class__.SA_Pair(left,right,straight)
        # self.actionTable[((tuple(snake), tuple(self.appleHistory[-1]), tuple(snake[-1])))] = reward
        # return decision 
        










                #Get Straight, Right, and Left
        # GoLeft = self.LocalToGlobalDir("left")
        # GoRight = self.LocalToGlobalDir("right")
        # GoStraight = self.LocalToGlobalDir("straight")

        # #Get Action Values in all 3 directions    
        # Q_Table_Left = self.GetStateValue(moveSnake(snake_copy,GoLeft))
        # Q_Table_Right = self.GetStateValue(moveSnake(snake_copy, GoRight))
        # Q_Table_Straight = self.GetStateValue(moveSnake(snake_copy,GoStraight))



        # #move snake 
        # if(explore < 10):
        #         god = random.randint(1,3)
        #         decision = super().getDirection()
                
        # else:
        #         if DirectionString != "tie":
        #             decision =  self.LocalToGlobalDir(DirectionString)
        #             R = self.GetNextReward(moveSnake(snake, self.LocalToGlobalDir(DirectionString)))
        #         else:
        #             decision =  super().getDirection()#self.directionHistory[-1]
        #             R = self.GetNextReward(moveSnake(snake, super().getDirection()))

        # # MaxQprime = max(Qprime.left, Qprime.right, Qprime.straight)        

        
        # # Qpi + alpha * (R + gama * Qprime-Qpi)



    
                # if reward.left >reward.straight and reward.right > reward.straight:
                #     decision =  self.LocalToGlobalDir("straight")
                
                # elif reward.right > reward.left and  reward.straight > reward.left:
                #     decision =  self.LocalToGlobalDir("left")

                # elif reward.straight > reward.right and reward.left > reward.right:
                #     decision =  self.LocalToGlobalDir("right")
                # else:
                #     decision =  super().getDirection()#self.directionHistory[-1]

        



        
        
        # this has no directin safety so it can drive it into a wall. OOOPS 
        # QL will fix it? I hope
 
            



        

        # Q(S_t, A_t) ← Q(S_t, A_t) + α[R_(t+1) + γ max_a (Q(S_(t+1), a) - Q(S_t, A_t))]


        # pass



    def gameOver(self):
        # Add any end-of-game updates here (optional)
        super().gameOver()  # Keeps parent's score logging and resetPlayer()
        pass
