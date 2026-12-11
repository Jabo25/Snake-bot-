## Project: AI Algorithm Comparison
I am creating a snake bot that uses a GUI control system with drop-down menus to switch up the graphing method of the project. I want to experiment with Q-learning, sarsa, deep q learning, and try to wire the fruit fly connectome  to play snake. 


## Start Demo 
#(algorithm selection button doesn't do anything now) 
Should run 100 rounds of snake. Pressing restart game should reset the snake game so that the speed can be changed. 

![Start demo](start_training.png)
---


### 1. `algorithms.py`
My game loop is a nightmare and the next big thing I'm fixing. I initially coded it in pygame before realizing I couldn't embed pygame into tkinter because pygame and tkinter both wanted to hog the main OS thread; without multithreading, the pygame loop stops tkinter from refreshing. I spent a day converting the loop to run in tkinter. However, tkinter is a bottleneck and loops slowly. I plan on converting the loops to python and having a function that animates the states of the array for me. 

### 2. `comparisons.py`
I splurged and made a gui, but to conform to the requirmentns, I am putting the comparisons in comparisons.py. Note that this entire file is vibe coded.  
the prompt I used: <can you go into comparisons.py and put all of the graphs in comparisons.py so that when I run comparisons.py it graphs all of the necisary things. thanks. not sure what the best way to do it is but I am sure visualizaitons are important. the small ones should run first and I would go for around 1 million game cycles for each agent.>
Second refinement prompt I used: <should be fore 1 million games and not 1 million movement decisions. would also be nice to have an animated graph to go with it for shits and giggles, but if the animation will take a long time don't do this thanks.>

Also, for the agent that does modified q learning, have that one graph the actual change in the weights of each huristic over time. thanks. make it look nice.
Run `python comparisons.py` to compare the greedy baseline, Q-learning, and
Modified Q-learning for one million completed games each. The report plots
score and survival-length trends, score distributions, and the Modified Q
heuristic weights over completed games. Use `--games 100` for a quick run;
the completed plots are saved as `comparison_results.png` and displayed.

![Start demo](snake_graph.png)


### 3. `demo.py`  
This file stores the GUI of my snake game. Pressing start training starts training. It also resets training right now. Still has some things that need adjusting, but these are quick fixes that will be separate from the main project. The biggest hurdle was setting up the GUI and embedding the graph. There is one bug that causes parts of the snake to not get animated during parts of the game, but it does not effect the physics of the game. 


### 4. `problems.py`  

Algorithm.py contains the agent object that controls the game. I wanted to set it up so that the agent had access to a bunch of game stats from the main file, and then, I could use inheritance to change the agent function. Ideally, I have the GUI spawn an agent and then pass the agent to the other file. There is a bug where when the apple is above the snake, the snake goes away from the apple before turning around and moving back towards the apple after it is made rational by running into a wall. 

###Delete below this for later but good reference. 
This file will contain the implementation of the problems you are solving with your AI algorithms.  
- Ensure that the problems are clearly defined and modular, so the algorithms can be easily tested on each.  
- For the **progress report**, this file should be fully implemented and require no major edits afterward.

---
