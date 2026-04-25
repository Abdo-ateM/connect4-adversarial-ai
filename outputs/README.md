# Tree Trace Outputs

This folder contains sample exported game-tree traces generated from the GUI using the `V` key.

- `tree_minimax.txt`: ASCII tree trace for minimax.
- `tree_alphabeta.txt`: ASCII tree trace for alpha-beta pruning.
- `tree_minimax.dot`: Graphviz DOT tree for minimax.
- `tree_alphabeta.dot`: Graphviz DOT tree for alpha-beta pruning.

To convert a DOT tree into an image locally:

```bash
dot -Tpng outputs/tree_alphabeta.dot -o outputs/tree_alphabeta.png
```
