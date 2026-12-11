


import threading
import multiprocessing
import queue
import subprocess
import sys
from pathlib import Path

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
_comparison_thread = None
_comparison_results = queue.Queue()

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


# AI wrote this because multithreading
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

# AI wrote this since it is threading hell. 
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

#I wrote, but AI debugged this because I would have never added the 
# dictionary lookup logic. I 100% originally put if statemetns there. 
# THe screen size was out of sync for a few of the files, so I used AI to fix that
# which is how i have this weird logic 
def setScreenSize(force_new_agent=False):
    global startedGameLoop, pauseAnimation, replay_generation
    if not stop_training():
        return

    selected_grid_size = {
        "Small": (4, 4),
        "Medium": (10, 10),
        "Large": (20, 20),
        "Extra Large": (50, 50),
    }[grid_size.get()]
    selected_algorithm = training_algorithm.get()
    agent_types = {
        "Fruit Fly": "FruitFly",
        "Q-learining": "Qlearning",
        "Distance Heuristic": "player",
        "Modified Q learning": "DoubleQlearning"

    }
    if selected_algorithm not in agent_types:
        raise RuntimeError(
            selected_algorithm,
            "is an algorithm that has not been implemented; please select another.",
        )

    agent_replaced = (
        force_new_agent
        or selected_grid_size != sn.GRID_SIZE
        or agent_types[selected_algorithm] != sn.agent.type
    )
    sn.GRID_SIZE = selected_grid_size
    sn.st.GRID_SIZE = sn.GRID_SIZE

    if agent_replaced:
        sn.reset = True
        if selected_algorithm == "Fruit Fly":
            sn.agent = sn.st.FruitFly()
        elif selected_algorithm == "Q-learining":
            sn.agent = sn.st.Qlearning()
        elif selected_algorithm == "Modified Q learning":
            sn.agent = sn.st.DoubleQlearning()
        else:
            sn.agent = sn.st.player()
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
        sn.GAMMA = Gamma.get()
    if Epsilon.get() != "":
        sn.EPSILON = Epsilon.get()
    sn.SQUARE_SIZE = (sn.RESOLUTION[0]/(sn.GRID_SIZE[0]),sn.RESOLUTION[1]/(sn.GRID_SIZE[1])) #body seg size
    sn.snake = [(sn.GRID_SIZE[0]/2, sn.GRID_SIZE[1]/2)]
    sn.SPEED = Speed.get()
    start_training()
    

                                                                            #DROP DOWN MENU's

"""Buttons are human made with the exception of 2 which were added by AI last minute"""

# Grid size dropdown.                   ROW 0                         CONTROLLER NAME = 
tk.Label( root, text="Grid size:",).grid(row=0, column=0, padx=5, pady=3, sticky=tk.W)
grid_size = ttk.Combobox( root, values=["Small", "Medium", "Large", "Extra Large"], state="readonly",)
grid_size.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)
grid_size.set("Large")


# Training Algorithm dropdown.          ROW 1
tk.Label(root, text="Algorithm:",).grid(row=1, column=0, padx=3, pady=5, sticky=tk.W)
training_algorithm = ttk.Combobox(root, values=["Fruit Fly", "Epsilon greedy", "Q-learining", "Modified Q learning", "NN", "Distance Heuristic"],state="readonly",)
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
# comments look like they were written by me. 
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
                        
                    
                        
                        
            
            
            # count = min(len(game["snake"]), len(game["apple"]))
            # for i in range(count):
            #     current_snake = game["snake"][i]
            #     if not current_snake:
            #         continue




        # # snake and apple position
        # snake_at_move = game["snake"][target_move_num - 1]  # index 1
        # apple_at_move = game["apple"][target_move_num - 1]  # index 1


        # for game in sn.agent.GameHistory:
        #     if game.empty:
        #         continue
        #     count = min(len(game["snake"]), len(game["apple"]))
        #     for i in range(count):
        #         current_snake = game["snake"][i]
        #         if not current_snake:
        #             continue

        #         canvas.delete("all")
        #         sn.canvas_rects.clear()
        #         sn.apple = tuple(game["apple"][i])

        #         for x, y in current_snake:
        #             renderSnake(x, y, False)

        #         canvas.update()
        #         time.sleep(0.05)
        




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


                
                

            # for _, row in game.iterrows():


            # count = min(len(game["snake"]), len(game["apple"]))
            # for i in range(count):
            #     current_snake = game["snake"][i]
            #     if not current_snake:
            #         continue

            #     canvas.delete("all")
            #     sn.canvas_rects.clear()
            #     sn.apple = tuple(game["apple"][i])

            #     # for x, y in current_snake:
            #     #     renderSnake(x, y, False)

            #     canvas.update()
            #     time.sleep(0.05)

# def runAnimation(canvas, *args, **kwargs):


#     for game in sn.agent.GameHistory:
#         if game.empty:
#             continue
#         count = min(len(game["snake"]), len(game["apple"]))
#         for i in range(count):
#             current_snake = game["snake"][i]
#             if not current_snake:
#                 continue

#             canvas.delete("all")
#             sn.canvas_rects.clear()
#             sn.apple = tuple(game["apple"][i])

#             for x, y in current_snake:
#                 renderSnake(x, y, False)

#             ax, ay = sn.apple
#             # canvas.create_rectangle(
#             #     sn.SQUARE_SIZE[0] * ax,
#             #     sn.SQUARE_SIZE[1] * ay,
#             #     sn.SQUARE_SIZE[0] * (ax + 1),
#             #     sn.SQUARE_SIZE[1] * (ay + 1),
#             #     fill=sn.FOOD_COLOR,
#             # )

#             canvas.update()
#             time.sleep(0.0001)


# AI-generated function mainly for prototype use
# def runAnimation(
#     canvas, game_number=None, step=0, frames=None, generation=None,
#     game_interval=10,):
#     global pauseAnimation, replay_generation

#     if generation is None:
#         generation = replay_generation

#     if pauseAnimation or generation != replay_generation:
#         return

#     if frames is None:
#         frames = []

#         def append_game(
#             snake_history, apple_history, score_history, replay_game_total,
#         ):
#             count = min(
#                 len(snake_history),
#                 len(apple_history),
#                 len(score_history),
#             )

#             for index in range(count):
#                 current_snake = snake_history[index]

#                 if not current_snake:
#                     continue

#                 frames.append(
#                     (
#                         tuple(tuple(segment) for segment in current_snake),
#                         tuple(apple_history[index]),
#                         score_history[index],
#                         replay_game_total,
#                     )
#                 )

#         agent = sn.agent

#         training_active = (
#             _game_loop_thread is not None
#             and _game_loop_thread.is_alive()
#             and sn.gameTotal < sn.EPOCHS
#         )

#         completed_games = tuple(agent.GameHistory)

#         if game_number is None:
#             replay_games = [
#                 (
#                     list(game["snake"]),
#                     list(game["apple"]),
#                     list(game["score"]),
#                     i + 1,
#                 )
#                 for i, game in enumerate(completed_games)
#                 if not game.empty and (i + 1) % game_interval == 0
#             ]

#         elif 0 <= game_number < len(completed_games):
#             game = completed_games[game_number]

#             replay_games = (
#                 [
#                     (
#                         list(game["snake"]),
#                         list(game["apple"]),
#                         list(game["score"]),
#                         game_number + 1,
#                     )
#                 ]
#                 if not game.empty
#                 else []
#             )

#         elif game_number == len(completed_games) and not training_active:
#             replay_games = [
#                 (
#                     list(agent.snakeHistory),
#                     list(agent.appleHistory),
#                     list(agent.scoreHistory),
#                     game_number + 1,
#                 )
#             ]
#         else:
#             replay_games = []

#         for game_data in replay_games:
#             append_game(*game_data)

#     # Handle empty replay history
#     if not frames:
#         canvas.delete("all")

#         if game_number is None:
#             empty_history_message = (
#                 f"No completed games at the {game_interval}-game interval yet"
#                 if training_active
#                 else f"No games match the {game_interval}-game interval"
#             )
#         else:
#             empty_history_message = (
#                 "The selected game is not completed yet"
#                 if training_active
#                 else "The selected game is not available in history"
#             )

#         canvas.create_text(
#             (canvas.winfo_width() or 600) / 2,
#             (canvas.winfo_height() or 600) / 2,
#             text=empty_history_message,
#             fill="white",
#         )

#         pauseAnimation = True
#         showGame.config(text="Replay")
#         return

#     # Handle replay completion
#     if step >= len(frames):
#         canvas.create_text(
#             (canvas.winfo_width() or 600) / 2,
#             (canvas.winfo_height() or 600) / 2,
#             text="Replay Complete",
#             fill="white",
#             font=("Arial", 12),
#         )

#         pauseAnimation = True
#         showGame.config(text="Replay")
#         return

#     # Retrieve the current frame
#     current_snake, apple, replay_score, replay_game_total = frames[step]

#     sn.label.config(
#         text=f"Score: {replay_score} game total:{replay_game_total}"
#     )

#     # Clear previous frame
#     canvas.delete("all")
#     sn.canvas_rects.clear()

#     # Set current apple so renderSnake can access it
#     sn.apple = apple

#     # Draw snake using your existing renderSnake function
#     for x, y in current_snake:
#         renderSnake(x, y, False)

#     # Draw apple separately
#     size_x, size_y = sn.SQUARE_SIZE
#     apple_x, apple_y = apple

#     canvas.create_rectangle(
#         apple_x * size_x,
#         apple_y * size_y,
#         (apple_x + 1) * size_x,
#         (apple_y + 1) * size_y,
#         fill=sn.FOOD_COLOR,
#         outline="black",
#     )

#     # Schedule the next frame
#     if step + 1 < len(frames):
#         delay = Speed.get()

#         if frames[step + 1][3] != replay_game_total:
#             delay *= 4

#         canvas.after(
#             delay,
#             lambda s=step + 1, saved_frames=frames, g=game_number, r=generation:
#                 runAnimation(
#                     canvas, g, s, saved_frames, r,
#                     game_interval=game_interval,
#                 ),
#         )

#     else:
#         def show_replay_complete():
#             global pauseAnimation

#             if generation == replay_generation and not pauseAnimation:
#                 canvas.create_text(
#                     (canvas.winfo_width() or 600) / 2,
#                     (canvas.winfo_height() or 600) / 2,
#                     text="Replay Complete",
#                     fill="white",
#                     font=("Arial", 12),
#                 )

#                 pauseAnimation = True
#                 showGame.config(text="Replay")

#         canvas.after(
#             Speed.get(),
#             show_replay_complete,
#         )


# def runAnimation(
#     canvas, game_number=None, step=0, frames=None, generation=None,
#     game_interval=10,
# ):
#     global pauseAnimation, replay_generation





#     if generation is None:
#         generation = replay_generation

#     # Stop outdated or paused animations
#     if pauseAnimation or generation != replay_generation:
#         return

#     # Build replay frames only once
#     if frames is None:
#         frames = []

#         def append_game(
#             snake_history, apple_history, score_history, replay_game_total
#         ):
#             count = min(
#                 len(snake_history),
#                 len(apple_history),
#                 len(score_history),
#             )

#             for index in range(count):
#                 current_snake = snake_history[index]

#                 if not current_snake:
#                     continue

#                 frames.append((
#                     tuple(tuple(segment) for segment in current_snake),
#                     tuple(apple_history[index]),
#                     score_history[index],
#                     replay_game_total,
#                 ))

#         agent = sn.agent

#         training_active = (
#             _game_loop_thread is not None
#             and _game_loop_thread.is_alive()
#             and sn.gameTotal < sn.EPOCHS
#         )

#         completed_games = tuple(agent.GameHistory)

#         if game_number is None:
#             replay_games = [
#                 (
#                     list(game["snake"]),
#                     list(game["apple"]),
#                     list(game["score"]),
#                     i + 1,
#                 )
#                 for i, game in enumerate(completed_games)
#                 if not game.empty and (i + 1) % game_interval == 0
#             ]

#         elif 0 <= game_number < len(completed_games):
#             game = completed_games[game_number]

#             replay_games = (
#                 [
#                     (
#                         list(game["snake"]),
#                         list(game["apple"]),
#                         list(game["score"]),
#                         game_number + 1,
#                     )
#                 ]
#                 if not game.empty else []
#             )

#         elif game_number == len(completed_games) and not training_active:
#             replay_games = [
#                 (
#                     list(agent.snakeHistory),
#                     list(agent.appleHistory),
#                     list(agent.scoreHistory),
#                     game_number + 1,
#                 )
#             ]

#         else:
#             replay_games = []

#         for game_data in replay_games:
#             append_game(*game_data)

#     # Handle empty history
#     if not frames:
#         canvas.delete("all")

#         canvas.create_text(
#             (canvas.winfo_width() or 600) / 2,
#             (canvas.winfo_height() or 600) / 2,
#             text="No replay history available",
#             fill="white",
#         )

#         pauseAnimation = True
#         showGame.config(text="Replay")
#         return

#     # Handle replay completion
#     if step >= len(frames):
#         pauseAnimation = True
#         showGame.config(text="Replay")
#         return

#     # Get current frame
#     current_snake, apple, replay_score, replay_game_total = frames[step]

#     # Update score
#     sn.label.config(
#         text=f"Score: {replay_score} game total:{replay_game_total}"
#     )

#     # Clear canvas
#     canvas.delete("all")
#     sn.canvas_rects.clear()

#     # Set apple BEFORE calling your renderer
#     sn.apple = apple

#     # Draw snake using YOUR ORIGINAL renderSnake
#     for x, y in current_snake:
#         renderSnake(x, y, False)

#     # Schedule next frame
#     if step + 1 < len(frames):

#         delay = Speed.get()

#         if frames[step + 1][3] != replay_game_total:
#             delay *= 4

#         canvas.after(
#             delay,
#             lambda s=step + 1, saved_frames=frames, g=game_number, r=generation:
#                 runAnimation(
#                     canvas,
#                     g,
#                     s,
#                     saved_frames,
#                     r,
#                     game_interval=game_interval,
#                 ),
#         )

#     else:
#         def show_replay_complete():
#             global pauseAnimation

#             if generation == replay_generation and not pauseAnimation:
#                 canvas.create_text(
#                     (canvas.winfo_width() or 600) / 2,
#                     (canvas.winfo_height() or 600) / 2,
#                     text="Replay Complete",
#                     fill="white",
#                     font=("Arial", 12),
#                 )

#                 pauseAnimation = True
#                 showGame.config(text="Replay")

#         canvas.after(Speed.get(), show_replay_complete)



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



# #the messagebox stuff was added by ai was done by me origianlly 
# def on_replay():
#     global pauseAnimation, replay_generation
    
    



    
#     if pauseAnimation == True:
#         if (
#             _game_loop_thread is not None
#             and _game_loop_thread.is_alive()
#             and sn.gameTotal < sn.EPOCHS
#         ):
#             messagebox.showinfo(
#                 "Training in progress",
#                 "Replay available when training is done.",
#             )
#             return

#         game_number_text = gameTotal.get().strip()
#         if game_number_text:
#             try:
#                 game_number = int(game_number_text) - 1
#             except ValueError:
#                 messagebox.showerror(
#                     "Invalid game number",
#                     "Enter a positive game number, or leave it blank to replay every N games.",
#                 )
#                 return
#             if game_number < 0:
#                 messagebox.showerror(
#                     "Invalid game number",
#                     "Game numbers start at 1.",
#                 )
#                 return
#         else:
#             game_number = None

#         if game_number is None:
#             try:
#                 game_interval = int(replayInterval.get().strip())
#             except ValueError:
#                 messagebox.showerror(
#                     "Invalid replay interval",
#                     "Enter a positive interval, such as 10 to replay games 10, 20, 30, and so on.",
#                 )
#                 return
#             if game_interval < 1:
#                 messagebox.showerror(
#                     "Invalid replay interval",
#                     "The replay interval must be at least 1.",
#                 )
#                 return
#         else:
#             game_interval = 1

#         replay_generation += 1
#         showGame.config(text="Stop Replay")
#         pauseAnimation = False
#         runAnimation(
#             sn.canvas,
#             game_number=game_number,
#             step=0,
#             generation=replay_generation,
#             game_interval=game_interval,
#         )
#     else:
#         showGame.config(text="Replay")
#         pauseAnimation = True
#         replay_generation += 1



    
#     # pass

#ai generated
def _comparison_worker():
    project_dir = Path(__file__).resolve().parent
    script_path = project_dir / "comparisons.py"
    output_path = project_dir / "comparison_results.png"
    try:
        subprocess.run(
            [
                sys.executable,
                str(script_path),
                "--output",
                str(output_path),
            ],
            cwd=project_dir,
            capture_output=True,
            text=True,
            check=True,
        )
    except subprocess.CalledProcessError as error:
        details = (error.stderr or error.stdout or str(error)).strip()
        _comparison_results.put((False, details[-1500:]))
    except OSError as error:
        _comparison_results.put((False, str(error)))
    else:
        _comparison_results.put((True, str(output_path)))

#ai gnerated fu
def _poll_comparison_result():
    try:
        succeeded, details = _comparison_results.get_nowait()
    except queue.Empty:
        if _comparison_thread is not None and _comparison_thread.is_alive():
            root.after(250, _poll_comparison_result)
        else:
            comparisonButton.config(
                text="Generate Comparisons",
                state="normal",
            )
            messagebox.showerror(
                "Comparison failed",
                "The background comparison stopped without reporting a result.",
            )
        return

    comparisonButton.config(text="Generate Comparisons", state="normal")
    if succeeded:
        messagebox.showinfo(
            "Comparisons complete",
            f"Per-model graphs were saved beside demo.py using this prefix:\n{details}",
        )
    else:
        messagebox.showerror("Comparison failed", details)

#Ai generated function
def start_comparison_generation():
    global _comparison_thread
    if _comparison_thread is not None and _comparison_thread.is_alive():
        return

    comparisonButton.config(
        text="Comparisons Running...",
        state="disabled",
    )
    _comparison_thread = threading.Thread(
        target=_comparison_worker,
        daemon=True,
    )
    _comparison_thread.start()
    root.after(250, _poll_comparison_result)


showGame = ttk.Button(button_frame, text="Replay", command=on_replay)
# showGame = ttk.Button(button_frame, text="show training", command=lambda: runAnimation(sn.canvas))
showGame.grid(row=0, column=3, padx=(12, 4), pady=5)
comparisonButton = ttk.Button(
    button_frame,
    text="Generate Comparisons",
    command=start_comparison_generation,
)
comparisonButton.grid(row=0, column=4, padx=4, pady=5)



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
# is a complex process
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



"""all old code written from prototype versions below commented out"""
"""some of it I did write and had to discard and replace with ai written and augmented functions"""
"""due to time constraints and multithreading bugs I did not have time to fix"""
"""I am keeping this here for transparency. """
#runAnimation was coded by AI. I am writing this so prof knows
#this one uses my render snake function I coded. 
# The old renderSnake did not use my code
# I have to reconfigure my entire archetecture of my game to optimize for speed
# def runAnimation(canvas, step=0, snake_state=None, frame_count=None):
#     agent = sn.agent

#     if frame_count is None:
#         frame_count = min(
#             len(agent.snakeHistory),
#             len(agent.appleHistory),
#             len(agent.directionHistory),
#         )

#     if frame_count == 0:
#         canvas.delete("all")
#         canvas.create_text(
#             (canvas.winfo_width() or 600) / 2,
#             (canvas.winfo_height() or 600) / 2,
#             text="No game history to replay",
#             fill="white",
#         )
#         return

#     if step >= frame_count:
#         canvas.create_text(
#             (canvas.winfo_width() or 600) / 2,
#             (canvas.winfo_height() or 600) / 2,
#             text="Replay Complete",
#             fill="white",
#             font=("Arial", 12),
#         )
#         return

#     if snake_state is None:
#         current_snake = [
#             tuple(segment) for segment in agent.snakeHistory[step]
#         ]
#     else:
#         current_snake = list(snake_state)

#     canvas.delete("all")
#     sn.canvas_rects.clear()
#     apple_rect_id = None

#     def draw_segment(x, y):
#         nonlocal apple_rect_id

#         if apple_rect_id is not None:
#             canvas.delete(apple_rect_id)

#         before = set(canvas.find_all())
#         renderSnake(x, y, False)

#         for item_id in set(canvas.find_all()) - before:
#             if (
#                 canvas.type(item_id) == "rectangle"
#                 and canvas.itemcget(item_id, "fill") == sn.FOOD_COLOR
#             ):
#                 apple_rect_id = item_id

#     saved_apple = sn.apple
#     sn.apple = agent.appleHistory[step]
#     try:
#         # Draw body segments directly (renderSnake only draws head + apple)
#         for sx, sy in current_snake[1:]:
#             pixel_x = sn.SQUARE_SIZE[0] * sx
#             pixel_y = sn.SQUARE_SIZE[1] * sy
#             canvas.create_rectangle(
#                 pixel_x, pixel_y,
#                 pixel_x + sn.SQUARE_SIZE[0], pixel_y + sn.SQUARE_SIZE[1],
#                 fill=sn.SNAKE_COLOR, outline="black"
#             )

#         # Call renderSnake once for the head (it draws head + apple)
#         if current_snake:
#             hx, hy = current_snake[0]
#             draw_segment(hx, hy)
#     finally:
#         sn.apple = saved_apple

#     if step + 1 >= frame_count:
#         canvas.after(
#             100,
#             lambda: canvas.create_text(
#                 (canvas.winfo_width() or 600) / 2,
#                 (canvas.winfo_height() or 600) / 2,
#                 text="Replay Complete",
#                 fill="white",
#                 font=("Arial", 12),
#             ),
#         )
#         return

#     next_apple = agent.appleHistory[step + 1]
#     apple_changed = next_apple != agent.appleHistory[step]
#     previous_score = None
#     next_score = None
#     next_reset = False

#     if len(agent.scoreHistory) > step + 1:
#         previous_score = agent.scoreHistory[step]
#         next_score = agent.scoreHistory[step + 1]
#         next_reset = next_score < previous_score or (
#             apple_changed and next_score <= previous_score
#         )

#     has_step_counts = len(agent.stepsSinceLastApple) > step + 1
#     if (
#         not next_reset
#         and has_step_counts
#         and agent.stepsSinceLastApple[step] > 0
#         and agent.stepsSinceLastApple[step + 1] == 0
#         and (next_score is None or next_score <= previous_score)
#     ):
#         next_reset = True

#     duplicate_start = (
#         not apple_changed
#         and previous_score is not None
#         and next_score == previous_score
#         and has_step_counts
#         and agent.stepsSinceLastApple[step] == 0
#         and agent.stepsSinceLastApple[step + 1] == 0
#     )

#     dx, dy = agent.directionHistory[step]
#     next_head = (current_snake[0][0] + dx, current_snake[0][1] + dy)
#     moved_snake = [next_head] + current_snake

#     if not apple_changed:
#         moved_snake.pop()

#     collided = (
#         next_head[0] < 0
#         or next_head[0] >= sn.GRID_SIZE[0]
#         or next_head[1] < 0
#         or next_head[1] >= sn.GRID_SIZE[1]
#         or next_head in moved_snake[1:]
#     )
#     next_reset = next_reset or collided

#     if next_reset:
#         next_snake = [
#             tuple(segment) for segment in agent.snakeHistory[step + 1]
#         ]
#     elif duplicate_start:
#         next_snake = current_snake
#     else:
#         next_snake = moved_snake

#     canvas.after(
#         100,
#         lambda s=step + 1, state=next_snake, count=frame_count:
#             runAnimation(canvas, s, state, count),
#     )


# def plot():
#     global plot_canvas
#     plot_frame = ttk.Frame(root)
#     fig = makePlot()
#     print("Agent scores:", sn.agent.finalScoreList)
#     print("Figure created:", fig)
#     plot_canvas = FigureCanvasTkAgg(fig, master=plot_frame)
#     plot_canvas.draw()
#     plot_canvas.get_tk_widget().pack()
#     plot_frame.grid(row=0, column=4, rowspan=7, padx=20, pady=10)
    
# def plot():

    
#     plot_frame = ttk.Frame(root)  #attach plot frame to main window
    

#     fig = makePlot()
#     print("Agent scores:", sn.agent.finalScoreList)


#     print("Figure created:", fig)









#     canvas = FigureCanvasTkAgg(fig, master = plot_frame)  ##attach the plot to a canvas
#     canvas.draw()
#     # # canvas.draw_idle()

#     # # # placing the canvas on the Tkinter window
#     canvas.get_tk_widget().pack()

#     # # # creating the Matplotlib toolbar
#     # toolbar = NavigationToolbar2Tk(canvas,
#     #                                plot_frame)
#     # toolbar.update()
#     plot_frame.grid(row=0, column=4, rowspan=7, padx=20, pady=10)


#     # return plot_frame
#     # pass


# fig, ax = plt.subplots(figsize=(3, 2), dpi=80)
# (line,) = ax.plot([], [], label="Score")
# ax.set_title("Score")
# ax.set_xlabel("Game")
# ax.set_ylabel("Score")
# plot_canvas = None
# _last_plot_len = 0




#the plan for this:
    # have a create new agent button
    # the new agent button adds an agent onto a list. 
    # the start training trains that agent. 
    # and the stats will be handled. 
    # for a prototype agent, what I need to do is Um,,,,






    # new rendrring fubction idea:
        # passes dataframe to the gui which the gui can request from the main code. 
        # after the pull request, the gui makes the graph. 
        # the gui checks the name atribute of the agent. if the name atribute of the agent is different, new line on graph


        # root.after(1, makePlot)
# def plot():

    
#     plot_frame = ttk.Frame(root)  #attach plot frame to main window
    
#     fig = sn.agent.fig
    



#     print("Agent scores:", sn.agent.finalScoreList)


#     print("Figure created:", fig)





#     canvas = FigureCanvasTkAgg(fig, master = plot_frame)  ##attach the plot to a canvas
#     canvas.draw()
#     # # canvas.draw_idle()

#     # # # placing the canvas on the Tkinter window
#     canvas.get_tk_widget().pack()

#     # # # creating the Matplotlib toolbar
#     # toolbar = NavigationToolbar2Tk(canvas,
#     #                                plot_frame)
#     # toolbar.update()
#     plot_frame.grid(row=0, column=4, rowspan=7, padx=20, pady=10)


#     # return plot_frame
#     # pass
# def _update_plot():
#     """Poll agent scores and update plot on Tk main thread."""
#     global _last_plot_len
#     scores = list(sn.agent.finalScoreList)
#     n = len(scores)
#     if n > _last_plot_len:
#         _last_plot_len = n
#         games = list(range(1, n + 1))
#         line.set_xdata(games)
#         line.set_ydata(scores)
#         ax.relim()
#         ax.autoscale_view()
#         if plot_canvas is not None:
#             plot_canvas.draw_idle()
#     # keep polling every 200ms
#     root.after(200, _update_plot)




# showGame = ttk.Button(button_frame, text="show training", command=button)
# showGame.grid(row=0, column=3, padx=(80, 30), pady=5) 







# showGame = ttk.Button(button_frame, text="show training", command=button)
# showGame.grid(row=0, column=3, padx=7, pady=5)
# showGame = ttk.Button(root, text="Hide Game Play", command = button)
# showGame.grid(row=7, column=5, columnspan=2, padx=1, pady=5, sticky=tk.W)


# def updateGUI():
#     sn.label.config(
#         text=f"Score: {sn.score} game total: {sn.gameTotal}"
#     )

#     root.after(100, updateGUI)


# def start_training():
#     training_thread = threading.Thread(
#         target=sn.run,
#         args=(True,),
#         daemon=True
#     )

#     training_thread.start()

#     updateGUI()


# plot function is created for 
# plotting the graph in 
# tkinter window
