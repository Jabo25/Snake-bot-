"""Run headless Snake-agent comparisons and plot learning progress.

Run ``python comparisons.py --games 100`` for a short check, or omit
``--games`` to run one million completed games per agent.
The comparison graphs are saved together, and every recorded action state is
written to a CSV file.
"""
"""this entire file was vibe coded. I did not code it. It is for visualizations 

The prompt I used: 
"can you go into comparisons.py and put all of the graphs in comparisons.py so that when I run comparisons.py it graphs all of the necisary things. thanks. not sure what the best way to do it is but I am sure visualizaitons are important. the small ones should run first and I would go for around 1 million game cycles for each agent. Also, for the agent that does modified q learning, have that one graph the actual change in the weights of each huristic over time. thanks. make it look nice."
"""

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


def _capture_weights(agent, result, game_number):
    weights = list(getattr(agent, "huristicWeightList", []))
    if not weights:
        return
    if result["weights"] and result["weights"][-1] == weights:
        return
    result["weight_games"].append(game_number)
    result["weights"].append(weights)


def _finish_episode(
    agent,
    result,
    score,
    episode_cycles,
    action_csv_file=None,
    agent_name=None,
):
    agent.gameOver()
    game_number = len(result["scores"]) + 1
    result["game_numbers"].append(game_number)
    result["scores"].append(score)
    result["episode_lengths"].append(episode_cycles)
    _capture_weights(agent, result, game_number)

    if action_csv_file is not None and agent.GameHistory:
        history = agent.GameHistory[-1]
        action_data = history.copy()
        action_data.insert(0, "agent", agent_name)
        action_data.insert(1, "game", game_number)
        action_data.insert(2, "action_step", range(len(action_data)))
        action_data.to_csv(
            action_csv_file,
            header=action_csv_file.tell() == 0,
            index=False,
        )

    agent.GameHistory.clear()
    agent.finalScoreList.clear()
    if hasattr(agent, "HeadToTailDistance"):
        agent.HeadToTailDistance.clear()


def run_agent(
    agent,
    problems,
    max_games,
    seed,
    name,
    action_csv_file=None,
):
    """Run one agent until it completes ``max_games`` episodes."""
    if (
        hasattr(agent, "GetHeadToTailDistance")
        and not hasattr(agent, "HeadToTailDistance")
    ):
        agent.HeadToTailDistance = []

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
                _finish_episode(
                    agent,
                    result,
                    score,
                    episode_cycles,
                    action_csv_file=action_csv_file,
                    agent_name=name,
                )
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
    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    score_ax, length_ax, distribution_ax, weight_ax = axes.flat
    max_games = max((result["games"] for result in results), default=1)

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
        length_ax.plot(
            game_numbers,
            _moving_average(lengths),
            color=color,
            linewidth=2,
            label=f"{name} ({moving_average_window:,}-game mean)",
        )

    score_ax.set_title("Score per Game")
    score_ax.set_xlabel("Completed games")
    score_ax.set_ylabel("Apples eaten (score / 10)")
    score_ax.set_xlim(0, max_games)
    score_ax.legend(fontsize=8)
    score_ax.grid(alpha=0.25)

    length_ax.set_title("Survival Length")
    length_ax.set_xlabel("Completed games")
    length_ax.set_ylabel("Moves per game (adaptive moving average)")
    length_ax.set_xlim(0, max_games)
    length_ax.legend(fontsize=8)
    length_ax.grid(alpha=0.25)

    distribution_data = [
        result["scores"] for result in results if result["scores"]
    ]
    distribution_names = [
        result["name"] for result in results if result["scores"]
    ]
    if distribution_data:
        label_argument = (
            "tick_labels"
            if "tick_labels" in inspect.signature(distribution_ax.boxplot).parameters
            else "labels"
        )
        boxes = distribution_ax.boxplot(
            distribution_data,
            patch_artist=True,
            showmeans=True,
            showfliers=False,
            **{label_argument: distribution_names},
        )
        for box, name in zip(boxes["boxes"], distribution_names):
            box.set_facecolor(AGENT_COLORS[name])
            box.set_alpha(0.65)
    distribution_ax.set_title("Completed-Game Score Distribution")
    distribution_ax.set_ylabel("Score")
    distribution_ax.tick_params(axis="x", labelrotation=15, labelsize=8)
    distribution_ax.grid(axis="y", alpha=0.25)

    modified_result = next(
        (
            result
            for result in results
            if result["name"] == "Modified Q-learning"
        ),
        None,
    )
    if modified_result and modified_result["weights"]:
        weights = list(zip(*modified_result["weights"]))
        weight_games = list(modified_result["weight_games"])
        if weight_games[-1] < max_games:
            weight_games.append(max_games)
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
        weight_ax.set_xlim(0, max_games)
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

    fig.suptitle("Snake Agent Comparison", fontsize=16, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(output_path, dpi=160, bbox_inches="tight")
    print(f"Saved comparison plots to {output_path}")
    if show:
        plt.show()
    else:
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
        help="path for the combined comparison graph",
    )
    parser.add_argument(
        "--csv-output",
        default="comparison_actions.csv",
        help="path for the CSV containing every recorded action state",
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
    csv_path = Path(args.csv_output)
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    with csv_path.open("w", newline="", encoding="utf-8") as action_csv_file:
        for name, agent_class in agents:
            agent = agent_class()
            if getattr(agent, "fig", None) is not None:
                plt.close(agent.fig)

            print(
                f"\nRunning {name} for {args.games:,} completed games...",
                flush=True,
            )
            if args.verbose_agent:
                result = run_agent(
                    agent,
                    problems,
                    args.games,
                    args.seed,
                    name,
                    action_csv_file=action_csv_file,
                )
            else:
                with open(os.devnull, "w") as agent_log, redirect_stdout(agent_log):
                    result = run_agent(
                        agent,
                        problems,
                        args.games,
                        args.seed,
                        name,
                        action_csv_file=action_csv_file,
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
    print(f"Saved all action states to {csv_path}")


if __name__ == "__main__":
    main()
