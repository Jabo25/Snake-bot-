

"""Problems.py Functions I wrote with AI"""
# These 2 functions were generated 100% with generative AI. 
# These functions live in  modifiedQlearning.py. 
# However, I did spend a day reconfiguring qlearning class
#  so that I could have alturnating train and test phases. 
#  This last part was done with AI do save time. 
# I did write some psudocode of it and set up the system to test the two different weights by hand
# the AI generated the function to do the weight step and adjust the weights.
# 
# 100% AI here,m but had to spend time researching a weight selection method.  
def getTestWeights(self):
        """
        Generate a candidate weight combination by transferring
        a small amount of weight from one heuristic to another.

        All weights remain nonnegative and sum to 1.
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

        print("Current weights:", current_weights)
        print("Candidate weights:", self.canidateWeightList)

        return self.canidateWeightList

    # def setNextWeights(self):
    #     #this function is supposed to take the average score of the canidate weights and the actual weights and test them
    #     return self.huristicWeightList
# 100% AI code here. but had to spend time researching a weight selection method
def setNextWeights(self):
        """
        Compare average scores of current and candidate weights.
        Keep whichever combination performed better.
        """

        print("\n----- WEIGHT COMPARISON -----")

        print("Current average:", self.currentWeightScoreAvg)
        print("Candidate average:", self.canidateWeightScoreAvg)

        if self.canidateWeightScoreAvg > self.currentWeightScoreAvg:

            print("Candidate weights WIN!")

            return self.canidateWeightList.copy()

        else:

            print("Current weights WIN!")

            return self.huristicWeightList.copy()






"""this is all of the code from the GUI that AI was used on (took a long time to do gui)"""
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


# AI did embeding of graph
def embedded_root(*args, **kwargs):
    return root

# ai did embeding of graph
def embedded_label(master=None, *args, **kwargs):
    if master is root:
        master = game_frame
    return tk_label_factory(master, *args, **kwargs)

# AI canvas enbeding help
def embedded_canvas(master=None, *args, **kwargs):
    if master is root:
        master = game_frame
    return tk_canvas_factory(master, *args, **kwargs)




#added by AI 
WINDOW_SIZE = 50
HEURISTIC_KEY_LABELS = [
    "Snake / apple / head",
    "Head-tail / score",
]

#  AI slop code -- moving the updatePlot from the gui to 
# It was too slow when the agent made the graph; 
# moving the graph to the gui had threading compplications so AI rewrote it
# the previous version may have been more human generated. I used AI to add the 
# plot of the weights of the Huristics in modified Q learning
def _update_plot():
    """Poll agent scores and update plot on Tk main thread. Any function with blue comments is AI"""
    global _last_plot_len, _last_plot_agent, _last_weight_state

    agent = sn.agent
    scores = list(agent.finalScoreList)
    n = len(scores)
    scores_changed = agent is not _last_plot_agent or n != _last_plot_len

    if scores_changed:
        games = list(range(1, n + 1))

        # Raw scores
        raw_line.set_data(games, scores)

        # Moving average
        moving_averages = []

        for i in range(n):
            start = max(0, i - WINDOW_SIZE + 1)

            average = sum(scores[start:i + 1]) / len(scores[start:i + 1])

            moving_averages.append(average)

        avg_line.set_data(games, moving_averages)

        ax.relim()
        ax.autoscale_view()

        _last_plot_len = n
        _last_plot_agent = agent

    is_modified_q = getattr(agent, "type", None) == "DoubleQlearning"
    weight_title = "Heuristic Weights"
    weights = []
    if is_modified_q:
        candidate_weights = getattr(agent, "canidateWeightList", [])
        if (
            getattr(agent, "weightUpdate", False)
            and getattr(agent, "weightsTested", 0) == 1
            and candidate_weights
        ):
            weights = list(candidate_weights)
            weight_title = "Candidate Weights (evaluation)"
        else:
            weights = list(getattr(agent, "huristicWeightList", []))
            if getattr(agent, "weightUpdate", False):
                weight_title = "Current Weights (evaluation)"

    labels = HEURISTIC_KEY_LABELS[:len(weights)]
    labels.extend(
        f"Key {index + 1}"
        for index in range(len(labels), len(weights))
    )
    weight_state = (
        id(agent),
        is_modified_q,
        weight_title,
        tuple(labels),
        tuple(weights),
    )
    weights_changed = weight_state != _last_weight_state

    if weights_changed:
        weight_ax.clear()
        if is_modified_q and weights:
            weight_ax.set_axis_on()
            bars = weight_ax.barh(labels, weights)
            weight_ax.invert_yaxis()
            weight_ax.set_title(weight_title, fontsize=10)
            weight_ax.set_xlabel("Weight", fontsize=8)
            weight_ax.set_xlim(0, max(1.0, max(weights) * 1.2))
            weight_ax.tick_params(axis="y", labelsize=7)
            weight_ax.grid(axis="x", alpha=0.25)
            for bar, value in zip(bars, weights):
                weight_ax.text(
                    value + 0.02,
                    bar.get_y() + bar.get_height() / 2,
                    f"{value:.2f}",
                    ha="left",
                    va="center",
                    fontsize=7,
                )
        else:
            weight_ax.set_title("Heuristic Weights")
            message = (
                "Weights appear after the first decision"
                if is_modified_q
                else "Available for Modified Q learning"
            )
            weight_ax.text(
                0.5,
                0.5,
                message,
                ha="center",
                va="center",
                transform=weight_ax.transAxes,
            )
            weight_ax.set_axis_off()

        fig.tight_layout()
        _last_weight_state = weight_state

    if (scores_changed or weights_changed) and plot_canvas is not None:
        plot_canvas.draw_idle()

    root.after(200, _update_plot)



#ai generated function mainly for prototype uses 

# AI-generated function mainly for prototype use-- turned into final version. 
# I did write an original getAnimation function in one of my old versions, and 
# the AI took the runAnimation I coded and used it in the code. 
# It just happened to be a low priority thing for me to re-impliment again. 
def runAnimation(
    canvas, game_number=None, step=0, frames=None, generation=None,
    game_interval=10,
):
    global pauseAnimation, replay_generation
    if generation is None:
        generation = replay_generation
    if pauseAnimation or generation != replay_generation:
        return

    if frames is None:
        frames = []

        def append_game(
            snake_history, apple_history, score_history, replay_game_total,
        ):
            count = min(
                len(snake_history),
                len(apple_history),
                len(score_history),
            )
            for index in range(count):
                current_snake = snake_history[index]
                if not current_snake:
                    continue
                frames.append(
                    (
                        tuple(tuple(segment) for segment in current_snake),
                        tuple(apple_history[index]),
                        score_history[index],
                        replay_game_total,
                    )
                )

        agent = sn.agent
        training_active = (
            _game_loop_thread is not None
            and _game_loop_thread.is_alive()
            and sn.gameTotal < sn.EPOCHS
        )
        completed_games = tuple(agent.GameHistory)
        if game_number is None:
            replay_games = [
                (
                    list(game["snake"]),
                    list(game["apple"]),
                    list(game["score"]),
                    i + 1,
                )
                for i, game in enumerate(completed_games)
                if not game.empty and (i + 1) % game_interval == 0
            ]
        elif 0 <= game_number < len(completed_games):
            game = completed_games[game_number]
            replay_games = (
                [
                    (
                        list(game["snake"]),
                        list(game["apple"]),
                        list(game["score"]),
                        game_number + 1,
                    )
                ]
                if not game.empty
                else []
            )
        elif game_number == len(completed_games) and not training_active:
            replay_games = [
                (
                    list(agent.snakeHistory),
                    list(agent.appleHistory),
                    list(agent.scoreHistory),
                    game_number + 1,
                )
            ]
        else:
            replay_games = []

        for game_data in replay_games:
            append_game(*game_data)

    if not frames:
        canvas.delete("all")
        if game_number is None:
            empty_history_message = (
                f"No completed games at the {game_interval}-game interval yet"
                if training_active
                else f"No games match the {game_interval}-game interval"
            )
        else:
            empty_history_message = (
                "The selected game is not completed yet"
                if training_active
                else "The selected game is not available in history"
            )
        canvas.create_text(
            (canvas.winfo_width() or 600) / 2,
            (canvas.winfo_height() or 600) / 2,
            text=empty_history_message,
            fill="white",
        )
        pauseAnimation = True
        showGame.config(text="Replay")
        return

    if step >= len(frames):
        canvas.create_text(
            (canvas.winfo_width() or 600) / 2,
            (canvas.winfo_height() or 600) / 2,
            text="Replay Complete",
            fill="white",
            font=("Arial", 12),
        )
        pauseAnimation = True
        showGame.config(text="Replay")
        return

    current_snake, apple, replay_score, replay_game_total = frames[step]
    sn.label.config(
        text=f"Score: {replay_score} game total:{replay_game_total}"
    )

    canvas.delete("all")
    sn.canvas_rects.clear()
    size_x, size_y = sn.SQUARE_SIZE

    # Draw the snake body
    for sx, sy in current_snake[1:]:
        canvas.create_rectangle(
            sx * size_x,
            sy * size_y,
            (sx + 1) * size_x,
            (sy + 1) * size_y,
            fill=sn.SNAKE_COLOR,
            outline="black",
        )

    hx, hy = current_snake[0]
    canvas.create_rectangle(
        hx * size_x,
        hy * size_y,
        (hx + 1) * size_x,
        (hy + 1) * size_y,
        fill=sn.SNAKE_COLOR,
        outline="black",
    )
    apple_x, apple_y = apple
    canvas.create_rectangle(
        apple_x * size_x,
        apple_y * size_y,
        (apple_x + 1) * size_x,
        (apple_y + 1) * size_y,
        fill=sn.FOOD_COLOR,
        outline="black",
    )


    # Schedule the next frame
    if step + 1 < len(frames):
        delay = Speed.get()
        if frames[step + 1][3] != replay_game_total:
            delay *= 4
        canvas.after(
            delay,
            lambda s=step + 1, saved_frames=frames, g=game_number, r=generation:
                runAnimation(
                    canvas, g, s, saved_frames, r,
                    game_interval=game_interval,
                ),
        )
    else:
        def show_replay_complete():
            global pauseAnimation
            if generation == replay_generation and not pauseAnimation:
                canvas.create_text(
                    (canvas.winfo_width() or 600) / 2,
                    (canvas.winfo_height() or 600) / 2,
                    text="Replay Complete",
                    fill="white",
                    font=("Arial", 12),
                )
                pauseAnimation = True
                showGame.config(text="Replay")

        canvas.after(
            Speed.get(),
            show_replay_complete,
        )


# the clunky message box and game interval function was done by AI
# I did like one line but AI expanded this to 20, so it is mainly AI
def on_replay():
    global pauseAnimation, replay_generation
    if pauseAnimation == True:
        game_number_text = gameTotal.get().strip()
        if game_number_text:
            try:
                game_number = int(game_number_text) - 1
            except ValueError:
                messagebox.showerror(
                    "Invalid game number",
                    "Enter a positive game number, or leave it blank to replay every N games.",
                )
                return
            if game_number < 0:
                messagebox.showerror(
                    "Invalid game number",
                    "Game numbers start at 1.",
                )
                return
        else:
            game_number = None

        if game_number is None:
            try:
                game_interval = int(replayInterval.get().strip())
            except ValueError:
                messagebox.showerror(
                    "Invalid replay interval",
                    "Enter a positive interval, such as 10 to replay games 10, 20, 30, and so on.",
                )
                return
            if game_interval < 1:
                messagebox.showerror(
                    "Invalid replay interval",
                    "The replay interval must be at least 1.",
                )
                return
        else:
            game_interval = 1

        replay_generation += 1
        showGame.config(text="Stop Replay")
        pauseAnimation = False
        runAnimation(
            sn.canvas,
            game_number=game_number,
            step=0,
            generation=replay_generation,
            game_interval=game_interval,
        )
    else:
        showGame.config(text="Replay")
        pauseAnimation = True
        replay_generation += 1



# 100% ai generated function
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

# 100% AI generated functio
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

#100% AI generated function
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






"""This is comparisons.py. it is 100% AI generated. took  around 15-20 minutes to do this"""
import argparse
from contextlib import redirect_stdout
import inspect
import math
import os
from pathlib import Path
import random
import sys
import time

import matplotlib.pyplot as plt


DEFAULT_GAMES_PER_AGENT = 1_000_000
GRID_SIZE = (4, 4)
AGENT_COLORS = {
    "Greedy baseline": "#4C78A8",
    "Q-learning": "#F58518",
    "Modified Q-learning": "#54A24B",
}
HEURISTIC_LABELS = [
    "Snake / apple / head",
    "Head-tail / score",
]


def _positive_int(value):
    count = int(value)
    if count < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return count


def _moving_average_window(count):
    if count < 1:
        return 0
    return min(count, max(10, int(math.sqrt(count) * 10)))


def _moving_average(values, window=None):
    if not values:
        return []
    if window is None:
        window = _moving_average_window(len(values))
    window = min(len(values), max(1, window))
    averages = []
    running_total = 0
    for index, value in enumerate(values):
        running_total += value
        if index >= window:
            running_total -= values[index - window]
        averages.append(running_total / min(index + 1, window))
    return averages


def _output_path(output_path, suffix):
    output_path = Path(output_path)
    extension = output_path.suffix or ".png"
    stem = output_path.stem if output_path.suffix else output_path.name
    return output_path.with_name(f"{stem}_{suffix}{extension}")


def _capture_weights(agent, result, game_number):
    weights = list(getattr(agent, "huristicWeightList", []))
    if not weights:
        return
    if result["weights"] and result["weights"][-1] == weights:
        return
    result["weight_games"].append(game_number)
    result["weights"].append(weights)


def _finish_episode(agent, result, score, episode_cycles):
    agent.gameOver()
    game_number = len(result["scores"]) + 1
    result["game_numbers"].append(game_number)
    result["scores"].append(score)
    result["episode_lengths"].append(episode_cycles)
    _capture_weights(agent, result, game_number)

    # The learner retains per-step DataFrames for the interactive demo. They
    # are not needed for aggregate comparisons and would grow without bound.
    agent.GameHistory.clear()
    agent.finalScoreList.clear()
    if hasattr(agent, "HeadToTailDistance"):
        agent.HeadToTailDistance.clear()


def run_agent(agent, problems, max_games, seed, name):
    """Run one agent until it completes ``max_games`` episodes."""
    random.seed(seed)
    result = {
        "name": name,
        "game_numbers": [],
        "scores": [],
        "episode_lengths": [],
        "weight_games": [],
        "weights": [],
        "games": 0,
        "movement_decisions": 0,
    }

    board_cells = GRID_SIZE[0] * GRID_SIZE[1]
    progress_interval = max(1, max_games // 10)
    started_at = time.perf_counter()
    while result["games"] < max_games:
        snake = [(GRID_SIZE[0] // 2, GRID_SIZE[1] // 2)]
        apple = random.choice(
            [
                (x, y)
                for x in range(GRID_SIZE[0])
                for y in range(GRID_SIZE[1])
                if (x, y) not in snake
            ]
        )
        direction = (0, 1)
        score = 0
        steps_since_food = 0
        episode_cycles = 0
        agent.addStats(snake, apple, steps_since_food, score, direction)

        while True:
            direction = agent.getDirection()
            _capture_weights(agent, result, result["games"] + 1)
            old_tail = snake[-1]
            next_snake = problems.moveSnake(snake, direction)
            result["movement_decisions"] += 1
            episode_cycles += 1

            ate_food = next_snake[0] == apple
            if ate_food:
                next_snake.append(old_tail)
                score += 10
                steps_since_food = 0
                if len(next_snake) < board_cells:
                    free_cells = [
                        (x, y)
                        for x in range(GRID_SIZE[0])
                        for y in range(GRID_SIZE[1])
                        if (x, y) not in next_snake
                    ]
                    apple = random.choice(free_cells)
            else:
                steps_since_food += 1

            collision = problems.collisionCheck(next_snake)
            won = len(next_snake) >= board_cells
            agent.addStats(next_snake, apple, steps_since_food, score, direction)
            snake = next_snake

            if collision or won:
                _finish_episode(agent, result, score, episode_cycles)
                result["games"] += 1
                break

        if result["games"] % progress_interval == 0:
            elapsed = time.perf_counter() - started_at
            print(
                f"{name}: {result['games']:,}/{max_games:,} games; "
                f"{result['movement_decisions']:,} moves; "
                f"{elapsed:.1f}s elapsed",
                file=sys.stderr,
                flush=True,
            )

    result["elapsed_seconds"] = time.perf_counter() - started_at
    return result


def _plot_results(results, output_path, show):
    figures = []
    for result in results:
        name = result["name"]
        color = AGENT_COLORS[name]
        game_numbers = result["game_numbers"]
        scores = result["scores"]
        lengths = result["episode_lengths"]
        if not scores:
            continue

        moving_average_window = _moving_average_window(len(scores))
        stride = max(1, len(scores) // 2500)
        fig, axes = plt.subplots(1, 3, figsize=(12, 4.5))
        score_ax, length_ax, distribution_ax = axes
        score_ax.plot(
            game_numbers[::stride],
            scores[::stride],
            color=color,
            alpha=0.16,
            linewidth=0.8,
        )
        score_ax.plot(
            game_numbers,
            _moving_average(scores),
            color=color,
            linewidth=2,
            label=f"{moving_average_window:,}-game mean",
        )
        length_ax.plot(
            game_numbers,
            _moving_average(lengths),
            color=color,
            linewidth=2,
            label=f"{moving_average_window:,}-game mean",
        )

        score_ax.set_title("Score per Game")
        score_ax.set_xlabel("Completed games")
        score_ax.set_ylabel("Apples eaten (score / 10)")
        score_ax.set_xlim(0, len(scores))
        score_ax.legend(fontsize=8)
        score_ax.grid(alpha=0.25)

        length_ax.set_title("Survival Length")
        length_ax.set_xlabel("Completed games")
        length_ax.set_ylabel(
            f"Moves per game ({moving_average_window:,}-game mean)"
        )
        length_ax.set_xlim(0, len(scores))
        length_ax.legend(fontsize=8)
        length_ax.grid(alpha=0.25)

        label_argument = (
            "tick_labels"
            if "tick_labels" in inspect.signature(distribution_ax.boxplot).parameters
            else "labels"
        )
        box = distribution_ax.boxplot(
            [scores],
            patch_artist=True,
            showmeans=True,
            showfliers=False,
            **{label_argument: [name]},
        )
        box["boxes"][0].set_facecolor(color)
        box["boxes"][0].set_alpha(0.65)
        distribution_ax.set_title("Completed-Game Score Distribution")
        distribution_ax.set_ylabel("Score")
        distribution_ax.tick_params(axis="x", labelrotation=15, labelsize=8)
        distribution_ax.grid(axis="y", alpha=0.25)

        fig.suptitle(f"{name} Results", fontsize=15, fontweight="bold")
        fig.tight_layout(rect=(0, 0, 1, 0.92))
        filename_suffix = name.lower().replace(" ", "_").replace("-", "_")
        result_path = _output_path(output_path, filename_suffix)
        fig.savefig(result_path, dpi=160, bbox_inches="tight")
        print(f"Saved {name} graphs to {result_path}")
        figures.append(fig)

        if name == "Modified Q-learning":
            weight_fig, weight_ax = plt.subplots(figsize=(8, 4.5))
            if result["weights"]:
                weights = list(zip(*result["weights"]))
                weight_games = list(result["weight_games"])
                if weight_games[-1] < result["games"]:
                    weight_games.append(result["games"])
                for index, values in enumerate(weights):
                    label = (
                        HEURISTIC_LABELS[index]
                        if index < len(HEURISTIC_LABELS)
                        else f"Key {index + 1}"
                    )
                    weight_values = list(values)
                    if len(weight_values) < len(weight_games):
                        weight_values.append(weight_values[-1])
                    weight_ax.step(
                        weight_games,
                        weight_values,
                        where="post",
                        linewidth=2,
                        label=label,
                    )
                weight_ax.set_ylim(0, 1)
                weight_ax.set_xlim(0, result["games"])
                weight_ax.legend(fontsize=8)
            else:
                weight_ax.text(
                    0.5,
                    0.5,
                    "No Modified Q weight updates recorded",
                    ha="center",
                    va="center",
                    transform=weight_ax.transAxes,
                )
            weight_ax.set_title("Modified Q Heuristic Weights")
            weight_ax.set_xlabel("Completed games")
            weight_ax.set_ylabel("Weight")
            weight_ax.grid(alpha=0.25)
            weight_fig.tight_layout()
            weight_path = _output_path(
                output_path,
                "modified_q_learning_weights",
            )
            weight_fig.savefig(weight_path, dpi=160, bbox_inches="tight")
            print(f"Saved Modified Q weight graph to {weight_path}")
            figures.append(weight_fig)

    if show:
        plt.show()
    else:
        for fig in figures:
            plt.close(fig)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=(
            "Compare Snake agents over a fixed number of completed games "
            "per agent. Agents run from cheapest to most expensive."
        )
    )
    parser.add_argument(
        "--games",
        type=_positive_int,
        default=DEFAULT_GAMES_PER_AGENT,
        help=f"completed games per agent (default: {DEFAULT_GAMES_PER_AGENT:,})",
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--output",
        default="comparison_results.png",
        help="base filename for the per-agent graph images",
    )
    parser.add_argument(
        "--no-show",
        action="store_true",
        help="save the plots without opening a Matplotlib window",
    )
    parser.add_argument(
        "--verbose-agent",
        action="store_true",
        help="show debug output printed by the learning agents",
    )
    args = parser.parse_args(argv)

    import problems

    problems.GRID_SIZE = GRID_SIZE
    if hasattr(problems, "root"):
        problems.root.withdraw()
    agents = [
        ("Greedy baseline", problems.player),
        ("Q-learning", problems.Qlearning),
        ("Modified Q-learning", problems.DoubleQlearning),
    ]
    results = []

    for name, agent_class in agents:
        agent = agent_class()
        if getattr(agent, "fig", None) is not None:
            plt.close(agent.fig)

        print(
            f"\nRunning {name} for {args.games:,} completed games...",
            flush=True,
        )
        if args.verbose_agent:
            result = run_agent(agent, problems, args.games, args.seed, name)
        else:
            with open(os.devnull, "w") as agent_log, redirect_stdout(agent_log):
                result = run_agent(
                    agent, problems, args.games, args.seed, name
                )
        results.append(result)

        mean_score = (
            sum(result["scores"]) / len(result["scores"])
            if result["scores"]
            else 0
        )
        print(
            f"{name}: {len(result['scores']):,} completed games, "
            f"mean score {mean_score:.2f}, "
            f"max score {max(result['scores'], default=0)}, "
            f"{result['elapsed_seconds']:.1f}s"
        )

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    _plot_results(results, output_path, show=not args.no_show)


if __name__ == "__main__":
    main()
