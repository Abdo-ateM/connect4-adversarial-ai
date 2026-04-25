# Connect Four Adversarial AI

Interactive Connect Four game implemented with **Pygame**, featuring an AI opponent powered by **Minimax** and **Alpha-Beta Pruning**.

This project was built as an adversarial search project for Artificial Intelligence. It compares how Minimax and Alpha-Beta choose moves, how many nodes they expand, how long they take, and how pruning reduces unnecessary search.

## Features

- Play Connect Four against an AI agent.
- Switch between **Minimax** and **Alpha-Beta Pruning** during gameplay.
- Adjustable search depth.
- Heuristic evaluation function for board scoring.
- Runtime metrics shown in the GUI:
  - decision time
  - nodes expanded
  - leaf evaluations
  - pruned branches
- Export partial game trees as `.txt` and `.dot` files.
- Sample exported Minimax and Alpha-Beta traces included in `outputs/`.

## Why This Is Useful

This project demonstrates important AI concepts:

- adversarial search
- game-tree expansion
- minimax decision-making
- alpha-beta pruning
- heuristic evaluation
- algorithmic performance comparison
- visualization of search trees

For portfolio and internship applications, it shows practical understanding of AI search algorithms beyond simple ML notebooks.

## Project Structure

```text
connect4-adversarial-ai/
├── src/
│   ├── __init__.py
│   └── connect4_gui.py
├── outputs/
│   ├── README.md
│   ├── tree_minimax.txt
│   ├── tree_minimax.dot
│   ├── tree_alphabeta.txt
│   └── tree_alphabeta.dot
├── run_game.py
├── requirements.txt
├── PROJECT_SUMMARY.md
├── .gitignore
└── README.md
```

## Installation

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Game

```bash
python run_game.py
```

You can also run the main script directly:

```bash
python src/connect4_gui.py
```

## Controls

| Key / Action | Function |
|---|---|
| Mouse click | Place a player disc in a column |
| `A` | Switch AI to Alpha-Beta Pruning |
| `M` | Switch AI to Minimax |
| `+` / `-` | Increase or decrease search depth |
| `R` | Reset game |
| `V` | Export partial Minimax and Alpha-Beta game trees |

## Algorithm Comparison

The project compares Minimax and Alpha-Beta using the same board state and search depth.

Typical comparison metrics include:

- selected move
- execution time
- number of expanded nodes
- number of leaf evaluations
- number of pruned branches

Alpha-Beta usually chooses the same optimal move as Minimax but expands fewer nodes by ignoring branches that cannot improve the final decision.

## Tree Export

Press `V` during gameplay to export partial search trees:

```text
tree_minimax.txt
tree_minimax.dot
tree_alphabeta.txt
tree_alphabeta.dot
```

To convert a DOT file into a PNG image using Graphviz:

```bash
dot -Tpng outputs/tree_alphabeta.dot -o outputs/tree_alphabeta.png
```

## Tech Stack

- Python
- Pygame
- Minimax
- Alpha-Beta Pruning
- Graphviz DOT export

## Portfolio Note

This project is useful for demonstrating practical AI search, algorithm comparison, and GUI-based visualization. It complements machine-learning projects by showing understanding of classical AI techniques.
