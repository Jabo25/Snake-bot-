## Project: AI Algorithm Comparison
I am creating a snake bot that uses a GUI control system with drop-down menus to switch up the graphing method of the project. I want to experiment with Q-learning, sarsa, deep q learning, and try to wire the fruit fly connectome  to play snake. 



## Start Demo 
#(algorithm selection button doesn't do anything now) 
Should run 10,000-100,000 rounds of snake 

What the buttons do:
**New agent:** resets the graphs and selects the agent type in the menu
**Update params:** allows the user to update hyper parameters such as epsilon, gamma, and the number of games the agent can play mid training run.
**Generate Comparisons:** this button runs comparisons.py on a different thread allowing the user to explore the snake agent types while the long graphs are rendering and not hinder the speed of the playground
**Replay:** Replays the game of snake in the training
**Replay Frequency:** Interval between games shows in the replay. only This parameter only updates when a new agent is generated. 
**replay game ##** The user can select a game number such as game 1000 and type it in the box, when replay is clicked, it will replay the entire movement history of that exact snake game

**Render speed:** This is a slider that allows the user to change the speed of the replay of the game.
**Norm:** Allows the user to select l1,l2, or L infinity norm for snake agent. 
Start training also resets the game board if you want to change board sizes. The hide gameplay button is also functional. 

!![Q-Learning Comparison](comparisons%20in%20readme/demo2.png)

---


### 1. `algorithms.py`
This file stores the game loop. It was originally written in pygame, then moved to Tkinter, then the Tkinter was converted to normal python loops since I needed it to run on a separate thread to be fast. This resulted in some multi-threading complications which I fixed with AI. The majority of the code is my logic, but the spinning locks I made were replaced with actual python locks and keys stop_event.is_set(). My optimization choices increased the speed of code execution by over 10x and was worth it. 

### 2. `comparisons.py`  
I did make a gui, but I also have comparisons.py to conform to the requirements. The entire file in comparisons.py is vibe coded, but it runs 1 million games on each type of small snake algorithm with the exception of the fruit fly brain which I did not put in the prompt. It takes a decent amount of time to run and can be activated from the main snake window if needed. 
![Greedy Baseline Comparison](comparisons%20in%20readme/comparison_results_greedy_baseline.png)
![Modified Q-Learning Comparison](comparisons%20in%20readme/comparison_results_modified_q_learning.png)
![Modified Q-Learning Weights Comparison](comparisons%20in%20readme/comparison_results_modified_q_learning_weights.png)
![Q-Learning Comparison](comparisons%20in%20readme/comparison_results_q_learning.png)



### 3. `demo.py`  
This file stores the GUI of my snake game. Pressing start training starts training. It also resets training right now. Still has some things that need adjusting, but these are quick fixes that will be separate from the main project. The biggest hurdle was setting up the GUI and embedding the graph. There is one bug that causes parts of the snake to not get animated during parts of the game, but it does not effect the physics of the game. 
![Q-Learning Comparison](comparisons%20in%20readme/demo.png)
![Q-Learning Comparison](comparisons%20in%20readme/demo3.png)







### 4. `problems.py`  
Algorithm.py contains the agent object that controls the game. I wanted to set it up so that the agent had access to a bunch of game stats from the main file, and then, I could use inheritance to change the agent function. Ideally, I have the GUI spawn an agent and then pass the agent to the other file. There is a bug where when the apple is above the snake, the snake goes away from the apple before turning around and moving back towards the apple after it is made rational by running into a wall. 

### 5. `fly_connectome_agent.py`  
This file is what stores the fruit fly connectomb vibe coded portion of the project. At the moment, it appears something must have been deleted since it does not appear to do anything when I train the fruit fly on my computer.  It did work 2 weeks ago. 
I wrote a portion about this in the project report. I am including this because I spent a day researching how the fruitfully worked and decided it would be too complicated for me to implement in the timeframe I was given. However, this prototype is pretty cool and shows that it does work. 

### 6. `AI_functions.txt`  
This stores a list of every function I wrote with pure AI. I used a decent amount of AI for things since I had to rewrite code so much due to multithreading and gui bugs. I also go more in depth on this in the report and in project report. 
