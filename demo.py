


import threading
import multiprocessing

import tkinter as tk
from tkinter import messagebox, ttk
root = tk.Tk()
root.title("Complete Your Profile")
root.resizable(False, False)

# https://github.com/ua-ista-455/applied-nlp-fa26-pre-trained-lm-jabo25.git
from tkinter import * 
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import (FigureCanvasTkAgg, NavigationToolbar2Tk)

import threading
import time
startedGameLoop = False #tells to start game loop vs reset game
_game_loop_thread = None
_game_loop_stop_event = None

# Keep all form fields on the left
root.columnconfigure(0, weight=0)
root.columnconfigure(1, weight=0)

game_frame = ttk.Frame(root)
game_frame.grid(row=0, column=3, rowspan=7, padx=20, pady=10)

# snake_copy creates its own Tk window and enters mainloop during import.
# Route those calls into this GUI so its game canvas is embedded here.
tk_root_factory = tk.Tk
tk_label_factory = tk.Label
tk_canvas_factory = tk.Canvas
root_mainloop = root.mainloop

def embedded_root(*args, **kwargs):
    return root

def embedded_label(master=None, *args, **kwargs):
    if master is root:
        master = game_frame
    return tk_label_factory(master, *args, **kwargs)

# AI canvas enbeding help
def embedded_canvas(master=None, *args, **kwargs):
    if master is root:
        master = game_frame
    return tk_canvas_factory(master, *args, **kwargs)





tk.Tk = embedded_root
tk.Label = embedded_label
tk.Canvas = embedded_canvas

root.mainloop = lambda *args, **kwargs: None


# this try statement was also added by AI. 
# I should research how they work. 
# I know I had a weird bug here. 

# Temporarily redirects Tkinter calls from Algorithms.py into the existing GUI.
# Finally restores the original Tkinter functions after the import, even if it fails.
# -- AI generated this finally and try thing, but this generatin was as a refinement of existing code when i split functionality between files
try:
    import Algorithms as sn
finally:
    tk.Tk = tk_root_factory
    tk.Label = tk_label_factory
    tk.Canvas = tk_canvas_factory
    root.mainloop = root_mainloop


# Probably original title found on geeks4geeks
root.title("Complete Your Profile")
setScreenSize = False


# AI refactored this because multithreading
def start_training():
    global _game_loop_thread, _game_loop_stop_event, startedGameLoop
    if _game_loop_thread is not None and _game_loop_thread.is_alive():
        return

    _game_loop_stop_event = threading.Event()
    _game_loop_thread = threading.Thread(
        target=sn.run,
        args=(True, _game_loop_stop_event),
        daemon=True,
    )
    _game_loop_thread.start()
    startedGameLoop = True

"""my original non function:"""
# def start_training():
#     training_thread = threading.Thread(
#         target=sn.run,
#         args=(True,)
#     )
#     training_thread.start()




# AI refactored this since it is threading hell. 
def stop_training():
    global _game_loop_thread, _game_loop_stop_event, startedGameLoop
    if _game_loop_thread is not None and _game_loop_thread.is_alive():
        _game_loop_stop_event.set()
        _game_loop_thread.join(timeout=2)
        if _game_loop_thread.is_alive():
            messagebox.showerror(
                "Could not stop training",
                "The game loop did not stop safely. No state was reset.",
            )
            return False

    _game_loop_thread = None
    _game_loop_stop_event = None
    startedGameLoop = False
    return True

# coded by me.
# refactored version with multithreading added to my original function with ai assistance 
# dicts are the simplest way for this to work 
def setScreenSize(force_new_agent=False):
    # Track training and replay state across calls
    global startedGameLoop, pauseAnimation, replay_generation

    # Stop the background training thread first so shared game state does not change mid-step;
    # exit early if the thread could not stop safely
    if not stop_training():
        return

    old_grid_size = sn.GRID_SIZE
    old_agent = sn.agent

    # get grid sizes 
    if(grid_size.get() == "Small"):
        sn.GRID_SIZE = (4,4)
    if(grid_size.get() == "Medium"):
        sn.GRID_SIZE = (10,10)
    if(grid_size.get() == "Large"):
        sn.GRID_SIZE = (20,20)
    if(grid_size.get() == "Extra Large"):
        sn.GRID_SIZE = (50,50)

    sn.st.GRID_SIZE = sn.GRID_SIZE
    selected_algorithm = training_algorithm.get()

    # switched to dictionaries since it is the only thing that works for me
    agent_types = {
        "Q-learining": "Qlearning",
        "Double Q-learning": "DoubleQlearning",
        "Distance Heuristic": "player"
    }

    agent_classes = {
        "Q-learining": sn.st.Qlearning,
        "Double Q-learning": sn.st.DoubleQlearning,
        "Distance Heuristic": sn.st.player
    }

    agent_replaced = (force_new_agent
                      or sn.GRID_SIZE != old_grid_size
                      or agent_types[selected_algorithm] != getattr(old_agent, "type", None)
                      )

    # deals with multithreading things and resets params
    if agent_replaced:
        sn.agent = agent_classes[selected_algorithm]()
        sn.score = 0
        sn.gamesPlayed = 0
        sn.gameTotal = 0
        sn.apple = ()
        sn.direction = (0, 1)
        sn.state = False
        sn.gameOver = False
        sn.reset = False
        sn.label.config(text="Score: 0 game total:0")
        pauseAnimation = True
        replay_generation += 1
        showGame.config(text="Replay")

    sn.agent.norm = norm.get()
    if epochs.get() != "":
        sn.EPOCHS = int(epochs.get())
    if Gamma.get() != "":
        sn.GAMMA = float(Gamma.get())
    if Epsilon.get() != "":
        sn.EPSILON = float(Epsilon.get())

    sn.SQUARE_SIZE = (sn.RESOLUTION[0]/(sn.GRID_SIZE[0]),sn.RESOLUTION[1]/(sn.GRID_SIZE[1])) #body seg size

    sn.snake = [(sn.GRID_SIZE[0]//2, sn.GRID_SIZE[1]//2)]
    sn.direction = (0, 1)

    # Restore selected game speed
    sn.SPEED = Speed.get()
    start_training()


                                                                            #DROP DOWN MENU's

"""Buttons are human made with the exception of 2 which were added by AI last minute """

# Grid size dropdown.                   ROW 0                         CONTROLLER NAME = 
tk.Label( root, text="Grid size:",).grid(row=0, column=0, padx=5, pady=3, sticky=tk.W)
grid_size = ttk.Combobox( root, values=["Small", "Medium", "Large", "Extra Large"], state="readonly",)
grid_size.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)
grid_size.set("Large")


# Training Algorithm dropdown.          ROW 1
tk.Label(root, text="Algorithm:",).grid(row=1, column=0, padx=3, pady=5, sticky=tk.W)
training_algorithm = ttk.Combobox(root, values=["Q-learining", "Double Q-learning",  "Distance Heuristic"],state="readonly",)
training_algorithm.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)
training_algorithm.set("Distance Heuristic")

# norm dropdown.                         ROW 2
tk.Label(root, text="Norm:",).grid(row=2, column=0, padx=1, pady=1, sticky=tk.W)
norm = ttk.Combobox(root, values=["L1", "L2", "Infinity"], state="readonly")
norm.grid(row=2, column=1, padx=1, pady=1, sticky=tk.W)
norm.set("L2")

                                                                        # PARAM ENTRY BOXES


# Epochs entry.                        ROW 3
tk.Label(root,text="epochs:",).grid(row=3, column=0, padx=5, pady=3, sticky=tk.W)
epochs = ttk.Entry(root)
epochs.grid(row=3, column=1, padx=5, pady=3, sticky=tk.W)
epochs.insert(0, 100)

# replay selection                    ROW 4-5
tk.Label(root, text="Replay\n game #").grid(row=4, column=0, padx=5, pady=3, sticky=tk.W)
gameTotal = ttk.Entry(root)
gameTotal.grid(row=4, column=1, padx=5, pady=3, sticky=tk.W)
tk.Label(root, text="Replay\n freqency:").grid(row=5, column=0, padx=5, pady=3, sticky=tk.W)
replayInterval = ttk.Entry(root, width=7)
replayInterval.grid(row=5, column=1, padx=5, pady=3, sticky=tk.W)
replayInterval.insert(0, "10")
pauseAnimation = True #tells which game number to animate 
replay_generation = 0


                                                                        # Slide controls
# Gamma.                               ROW 6
Gamma = tk.Scale(root, from_=0.0, to=1.0,    resolution=0.01, orient = tk.HORIZONTAL)
Gamma.grid(row=6, column=1, padx=5, pady=3, sticky=tk.W)
Gamma.set(0.1)
tk.Label(root, text="Gamma:", ).grid(row=6, column=0, padx=5, pady=3, sticky=tk.W)
Gamma.grid(row=6, column=1, padx=5, pady=4, sticky=tk.W)

# Epsilon                              ROW 7
Epsilon = tk.Scale(root, from_=0.0, to=1.0,    resolution=0.01,  orient = tk.HORIZONTAL)
Epsilon.grid(row=7, column=1, padx=5, pady=3, sticky=tk.W)
Epsilon.set(0.1)
tk.Label(root, text="Epsilon:", ).grid(row=7, column=0, padx=5, pady=3, sticky=tk.W)


# set Render Speed                      ROW 8
Speed = tk.Scale(root, from_=10, to=100, orient = tk.HORIZONTAL)
Speed.grid(row=8, column=1, padx=5, pady=3, sticky=tk.W)
tk.Label(root, text="Render \n Speed:", ).grid(row=8, column=0, padx=3, pady=5, sticky=tk.W)

                                                                #BOTTOM ROW BUTTONS HERE (ROW 9)
# this function was human writtten. 
def updateParams():
    global startedGameLoop
    if epochs.get() != "":
        sn.EPOCHS = int(epochs.get())
    if Gamma.get() != "":
        sn.GAMMA = Gamma.get()
        sn.st.GAMMA = sn.GAMMA
    if Epsilon.get() != "":
        sn.EPSILON = Epsilon.get()
        sn.st.EPSILON = sn.EPSILON
    sn.SPEED = Speed.get()

    sn.agent.norm = norm.get().lower()

    print("Updated norm:", sn.agent.norm)
    # gameOver = False

# reset buton                        ROW 8.               #command = reset (is in the snake file)

button_frame = ttk.Frame(root)
button_frame.grid(row=9, column=2, columnspan=4, sticky=tk.W, padx=5)

#this was human written with AI debugging
def reset_agent():
    global _last_plot_len, _last_plot_agent

    if not stop_training():
        return
    sn.reset = True
    # Reset game state
    sn.score = 0
    sn.gamesPlayed = 0
    sn.gameTotal = 0
    sn.snake = [(sn.GRID_SIZE[0]//2, sn.GRID_SIZE[1]//2)]
    sn.tail = sn.snake[-1]
    sn.apple = ()
    sn.direction = (0, 1)

    raw_line.set_data([], [])
    avg_line.set_data([], [])
    ax.relim()
    ax.autoscale_view()
    _last_plot_len = 0
    _last_plot_agent = sn.agent
    if plot_canvas is not None:
        plot_canvas.draw_idle()
    setScreenSize(force_new_agent=True)


reset = ttk.Button(button_frame, text="New Agent", command=reset_agent)
reset.grid(row=0, column=0, padx=3, pady=5)

stop = ttk.Button(button_frame, text="Update Params", command=updateParams)
stop.grid(row=0, column=2, padx=(65,10), pady=5)

start = ttk.Button(button_frame, text="Start Training", command=setScreenSize)
start.grid(row=0, column=1, padx=3, pady=5)


# I wrote this function in my original snake, but AI may have modified some of it 
def renderSnake(x,y, remove):
    print(x,y)
    # global  sn.color, canvas_rects, apple_rect_id, apple
    apple = sn.apple

    #evaluate for render glitch with apple generation removal. after eaten

    
   #add squares back
    pixel_x = sn.SQUARE_SIZE[0] * x
    pixel_y = sn.SQUARE_SIZE[1] * y

    if not remove:  #EATEN keep square
        rect_id = sn.canvas.create_rectangle(
            pixel_x,
            pixel_y,
            pixel_x + sn.SQUARE_SIZE[0],
            pixel_y + sn.SQUARE_SIZE[1],
            fill=sn.SNAKE_COLOR
        )
        sn.canvas_rects[(x, y)] = rect_id


        # apple removal
        pixel_x = sn.SQUARE_SIZE[0] * apple[0]
        pixel_y = sn.SQUARE_SIZE[1] * apple[1]
        apple_rect_id = sn.canvas.create_rectangle(
        pixel_x, pixel_y,
        pixel_x + sn.SQUARE_SIZE[0], pixel_y + sn.SQUARE_SIZE[1],
        fill=sn.FOOD_COLOR)
        rect_id = sn.canvas_rects.pop((apple[0], apple[1]), None)


    else:#DIDN'T EAT remove square
        # pygame.draw.rect(surface, (0,0,0), rect)
        rect_id = sn.canvas_rects.pop((x, y), None)
        
        #make new snake seg
        sn.canvas.create_rectangle(
            pixel_x,
            pixel_y,
            pixel_x + sn.SQUARE_SIZE[0],
            pixel_y + sn.SQUARE_SIZE[1],
            fill=sn.BG_COLOR,
            outline=sn.BG_COLOR
        )
        if rect_id is not None:
            sn.canvas.delete(rect_id)
        
        #make apple
        if remove:
                        # apple removal
            pixel_x = sn.SQUARE_SIZE[0] * apple[0]
            pixel_y = sn.SQUARE_SIZE[1] * apple[1]
            apple_rect_id = sn.canvas.create_rectangle(
            pixel_x, pixel_y,
            pixel_x + sn.SQUARE_SIZE[0], pixel_y + sn.SQUARE_SIZE[1],
            fill=sn.FOOD_COLOR)
            rect_id = sn.canvas_rects.pop((apple[0], apple[1]), None)
        # root.after(0, lambda: sn.label.config(text=f"Score: {sn.score} game total:{sn.gameTotal}"))


# this replays a specific round of snake 
def replayGame(canvas,game, gameNumber, *args, **kwargs):
    global pauseAnimation
    canvas.delete("all")
    sn.canvas_rects.clear()

    # game = sn.agent.GameHistory[gameNumber - 1]  # targets a certain game
    # snake_at_move = game["snake"][target_move_num - 1]  # index 1
    # snake_at_move = game["snake"][target_move_num - 1]  # index 1
    # apple_at_move = game["apple"][target_move_num - 1]  # index 1
    # game = sn.agent.GameHistory[target_game_num - 1]  # index 2


    for apple_position, snake_position, score in zip(game['apple'], game['snake'], game["score"]):
                if(pauseAnimation): #stops replay
                    break

            # this tells it what games it needs to skip
                canvas.delete("all")
                sn.canvas_rects.clear()
                sn.apple = tuple(apple_position) 

                # render snake
                for x, y in snake_position:
                    renderSnake(x, y, False)
                    # renderSnake(x, y, False)
                    # sn.label.config(text=f"Score: {gameNumber} game total:{score}")
                    sn.label.config(text=f"Score: {score} game total:{gameNumber}")
                canvas.update()

                # calculate the render speed 
                delay_seconds = max(0.0, Speed.get() / 1000.0)
                time.sleep(delay_seconds)
                        
                    
# written by me 
def runAnimation(canvas, *args, **kwargs):
    canvas.delete("all")
    sn.canvas_rects.clear()
    game_interval = None

    # Only runs the code if it does not cause an error
    # Except sets the interval to 0 if there is no error
    try:
        user_input = replayInterval.get().strip()
    except ValueError:
        game_interval = 1

    game_interval = int(user_input)
    game_number_text = gameTotal.get().strip()


    # make sure selected game exists
    if (game_number_text != "" and 1 <= int(game_number_text) <= len(sn.agent.GameHistory)):
        game = sn.agent.GameHistory[int(game_number_text) - 1]
        replayGame(canvas, game, int(game_number_text))
    else:
        for i, game in enumerate(sn.agent.GameHistory):
            if((i+1) % game_interval == 0):

                replayGame(canvas, game, i+1)


#the ai added features were removed
def on_replay():
    global pauseAnimation, replay_generation
    if pauseAnimation == True:
        replay_generation += 1
        showGame.config(text="Stop Replay")
        pauseAnimation = False
        
        runAnimation(
            sn.canvas,
            step=0,
            generation=replay_generation,
            game_interval=1,
        )

    else:
        showGame.config(text="Replay")
        pauseAnimation = True
        replay_generation += 1


showGame = ttk.Button(button_frame, text="Replay", command=on_replay)
# showGame = ttk.Button(button_frame, text="show training", command=lambda: runAnimation(sn.canvas))
showGame.grid(row=0, column=3, padx=(12, 4), pady=5)



import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(3.4, 3.8), dpi=80)
(raw_line,) = ax.plot([], [], alpha=0.25, label="Raw Score")
(avg_line,) = ax.plot([], [], linewidth=2, label="Moving Average")

ax.set_title("Learning Progress")
ax.set_xlabel("Game")
ax.set_ylabel("Final Score")
ax.legend()
fig.tight_layout()

plot_canvas = None
_last_plot_len = 0
_last_plot_agent = None
WINDOW_SIZE = 50


def _update_plot():
    """Poll agent scores and update the GUI plot on the Tk main thread."""
    global _last_plot_len, _last_plot_agent

    agent = sn.agent
    scores = list(agent.finalScoreList)
    n = len(scores)
    scores_changed = agent is not _last_plot_agent or n != _last_plot_len

    if scores_changed:
        games = list(range(1, n + 1))
        raw_line.set_data(games, scores)

        moving_averages = []
        for index in range(n):
            start = max(0, index - WINDOW_SIZE + 1)
            moving_averages.append(
                sum(scores[start:index + 1]) / (index - start + 1)
            )
        avg_line.set_data(games, moving_averages)

        ax.relim()
        ax.autoscale_view()

        _last_plot_len = n
        _last_plot_agent = agent

        if plot_canvas is not None:
            plot_canvas.draw_idle()

    root.after(200, _update_plot)

# Ok, written by me then after performance issues,
# I rewrote this AI assisted. Moving the plot logic from the agent to the gui
# is a complex process -- AI refactored. 
def plot():
    global plot_canvas
    plot_frame = ttk.Frame(root)
    # print("Agent scores:", sn.agent.finalScoreList) #debuging line
    plot_canvas = FigureCanvasTkAgg(fig, master=plot_frame)
    plot_canvas.draw()
    plot_canvas.get_tk_widget().pack()
    plot_frame.grid(row=0, column=4, rowspan=7, padx=20, pady=10)
    # start polling — no dependency on problems.py 
    root.after(200, _update_plot)
                            


if sn.gameTotal == 0 :
    plot()
# if(sn.gameOver): #this is old left over logiv from my spinning locks. 
    # plot_canvas.draw_idle()
    # plot()

root.mainloop()


# t2 = threading.Thread(target=root.mainloop())
# t2.start() 

