# Project Summary

This project implements a Connect Four game with an AI opponent using adversarial search.

## Algorithms

- **Minimax**: explores possible future moves and selects the move with the best worst-case outcome.
- **Alpha-Beta Pruning**: improves minimax by pruning branches that cannot influence the final decision.

## Implemented Features

- Interactive Pygame GUI.
- Switch between Minimax and Alpha-Beta during gameplay.
- Adjustable search depth.
- Heuristic evaluation based on center control, winning windows, blocking threats, and two/three-in-a-row patterns.
- Runtime metrics: nodes expanded, leaves evaluated, pruning count, and decision time.
- Exportable partial game trees in `.txt` and `.dot` formats.

## Why This Project Matters

The project demonstrates core AI concepts used in game-playing agents: state-space search, adversarial decision-making, heuristic evaluation, pruning, and empirical algorithm comparison.
