import time
import pygame
from dataclasses import dataclass
from typing import List, Optional, Tuple, Dict

ROWS = 6
COLS = 7

EMPTY = 0
PLAYER = 1
AI = 2

WINDOW = 4
INF = 10**18

VIS_DEPTH = 4         
VIS_NODE_LIMIT = 350  

# metrics
@dataclass
class Metrics:
    nodes_expanded: int = 0
    leaf_evals: int = 0
    pruned_branches: int = 0
    time_sec: float = 0.0

    def reset(self):
        self.nodes_expanded = 0
        self.leaf_evals = 0
        self.pruned_branches = 0
        self.time_sec = 0.0

# TREE LOGGER (for visualization)
@dataclass
class TNode:
    node_id: int
    depth: int
    move_col: Optional[int]          
    player_to_move: int
    value: Optional[int] = None      
    alpha: Optional[int] = None
    beta: Optional[int] = None
    pruned: bool = False             
    children: List[int] = None

    def __post_init__(self):
        if self.children is None:
            self.children = []

class TreeLogger:

    def __init__(self, node_limit=VIS_NODE_LIMIT, depth_limit=VIS_DEPTH):
        self.node_limit = node_limit
        self.depth_limit = depth_limit
        self.nodes: Dict[int, TNode] = {}
        self._next_id = 0
        self.root_id = self.new_node(depth=0, move_col=None, player_to_move=AI)

    def new_node(self, depth: int, move_col: Optional[int], player_to_move: int, pruned: bool = False) -> int:
        if depth > self.depth_limit:
            return -1
        if len(self.nodes) >= self.node_limit:
            return -1
        nid = self._next_id
        self._next_id += 1
        self.nodes[nid] = TNode(
            node_id=nid,
            depth=depth,
            move_col=move_col,
            player_to_move=player_to_move,
            pruned=pruned
        )
        return nid

    def add_child(self, parent_id: int, child_id: int):
        if parent_id == -1 or child_id == -1:
            return
        self.nodes[parent_id].children.append(child_id)

    def set_value(self, node_id: int, value: int):
        if node_id != -1:
            self.nodes[node_id].value = value

    def set_bounds(self, node_id: int, alpha: int, beta: int):
        if node_id != -1:
            self.nodes[node_id].alpha = alpha
            self.nodes[node_id].beta = beta

    def add_pruned_placeholders(self, parent_id: int, depth: int, remaining_moves: List[int], next_player: int):

        if parent_id == -1:
            return
        for col in remaining_moves:
            pid = self.new_node(depth=depth, move_col=col, player_to_move=next_player, pruned=True)
            self.add_child(parent_id, pid)

    def to_ascii(self) -> str:
        lines = []

        def dfs(nid: int, indent: str):
            if nid == -1:
                return
            n = self.nodes[nid]
            move = "ROOT" if n.move_col is None else f"c{n.move_col}"
            who = "AI" if n.player_to_move == AI else "P"
            pr = " [PRUNED]" if n.pruned else ""
            val = "" if n.value is None else f" v={n.value}"
            ab = ""
            if n.alpha is not None and n.beta is not None:
                ab = f" a={n.alpha} b={n.beta}"
            lines.append(f"{indent}{move} ({who}){val}{ab}{pr}")
            for ch in n.children:
                dfs(ch, indent + "  ")

        dfs(self.root_id, "")
        return "\n".join(lines)

    def to_dot(self, title: str = "Game Tree") -> str:
        out = []
        out.append("digraph G {")
        out.append("rankdir=TB;")
        out.append('node [shape=box, fontname="Arial"];')
        out.append(f'label="{title}"; labelloc="t"; fontsize=20;')

        for nid, n in self.nodes.items():
            move = "ROOT" if n.move_col is None else f"c{n.move_col}"
            who = "AI" if n.player_to_move == AI else "P"
            val = "" if n.value is None else f"\\nv={n.value}"
            ab = ""
            if n.alpha is not None and n.beta is not None:
                ab = f"\\na={n.alpha} b={n.beta}"
            pr = "\\nPRUNED" if n.pruned else ""
            label = f"{move} ({who}){val}{ab}{pr}"

            if n.pruned:
                out.append(f'{nid} [label="{label}", style="dashed", color="gray"];')
            else:
                out.append(f'{nid} [label="{label}"];')

        for nid, n in self.nodes.items():
            for ch in n.children:
                # dashed edges if child is pruned
                if ch != -1 and self.nodes.get(ch) and self.nodes[ch].pruned:
                    out.append(f'{nid} -> {ch} [style="dashed", color="gray"];')
                else:
                    out.append(f"{nid} -> {ch};")

        out.append("}")
        return "\n".join(out)

def create_board():
    return [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]

def valid_moves(board):
    return [c for c in range(COLS) if board[0][c] == EMPTY]

def next_open_row(board, col):
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == EMPTY:
            return r
    return -1

def apply_move(board, col, piece):
    r = next_open_row(board, col)
    if r == -1:
        raise ValueError("Column full")
    newb = [row[:] for row in board]
    newb[r][col] = piece
    return newb

def board_full(board):
    return all(board[0][c] != EMPTY for c in range(COLS))

def check_winner(board, piece):
    for r in range(ROWS):
        for c in range(COLS - 3):
            if all(board[r][c+i] == piece for i in range(4)):
                return True
    for c in range(COLS):
        for r in range(ROWS - 3):
            if all(board[r+i][c] == piece for i in range(4)):
                return True
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if all(board[r+i][c+i] == piece for i in range(4)):
                return True
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            if all(board[r-i][c+i] == piece for i in range(4)):
                return True
    return False

def is_terminal(board):
    if check_winner(board, PLAYER):
        return True, PLAYER
    if check_winner(board, AI):
        return True, AI
    if board_full(board):
        return True, None
    return False, None

def ordered_moves(moves):
    center = COLS // 2
    return sorted(moves, key=lambda c: abs(center - c))

# heurstic

def evaluate_window(window, piece):
    opp = PLAYER if piece == AI else AI
    score = 0
    cp = window.count(piece)
    co = window.count(opp)
    ce = window.count(EMPTY)

    if cp == 4:
        score += 100000
    elif cp == 3 and ce == 1:
        score += 120
    elif cp == 2 and ce == 2:
        score += 10

    if co == 3 and ce == 1:
        score -= 140
    elif co == 2 and ce == 2:
        score -= 10

    return score

def score_position(board, piece):
    score = 0
    center = COLS // 2
    center_count = sum(1 for r in range(ROWS) if board[r][center] == piece)
    score += center_count * 6

    for r in range(ROWS):
        for c in range(COLS - 3):
            score += evaluate_window([board[r][c+i] for i in range(4)], piece)
    for c in range(COLS):
        for r in range(ROWS - 3):
            score += evaluate_window([board[r+i][c] for i in range(4)], piece)
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            score += evaluate_window([board[r+i][c+i] for i in range(4)], piece)
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            score += evaluate_window([board[r-i][c+i] for i in range(4)], piece)

    return score


# Minmax + logger

def minimax(board, depth, maximizing, metrics: Metrics, logger: Optional[TreeLogger] = None, node_id: int = -1):
    metrics.nodes_expanded += 1
    term, winner = is_terminal(board)
    if depth == 0 or term:
        metrics.leaf_evals += 1
        if term:
            if winner == AI:
                val = 10**9
            elif winner == PLAYER:
                val = -10**9
            else:
                val = 0
        else:
            val = score_position(board, AI)
        if logger and node_id != -1:
            logger.set_value(node_id, val)
        return val, None

    moves = ordered_moves(valid_moves(board))

    if maximizing:
        best_val = -INF
        best_move = moves[0]
        for col in moves:
            child = apply_move(board, col, AI)
            child_id = -1
            if logger and node_id != -1:
                child_id = logger.new_node(depth=logger.nodes[node_id].depth + 1, move_col=col, player_to_move=PLAYER)
                logger.add_child(node_id, child_id)

            val, _ = minimax(child, depth - 1, False, metrics, logger, child_id)
            if val > best_val:
                best_val, best_move = val, col

        if logger and node_id != -1:
            logger.set_value(node_id, best_val)
        return best_val, best_move
    else:
        best_val = INF
        best_move = moves[0]
        for col in moves:
            child = apply_move(board, col, PLAYER)
            child_id = -1
            if logger and node_id != -1:
                child_id = logger.new_node(depth=logger.nodes[node_id].depth + 1, move_col=col, player_to_move=AI)
                logger.add_child(node_id, child_id)

            val, _ = minimax(child, depth - 1, True, metrics, logger, child_id)
            if val < best_val:
                best_val, best_move = val, col

        if logger and node_id != -1:
            logger.set_value(node_id, best_val)
        return best_val, best_move

def alphabeta(board, depth, alpha, beta, maximizing, metrics: Metrics, logger: Optional[TreeLogger] = None, node_id: int = -1):
    metrics.nodes_expanded += 1
    if logger and node_id != -1:
        logger.set_bounds(node_id, alpha, beta)

    term, winner = is_terminal(board)
    if depth == 0 or term:
        metrics.leaf_evals += 1
        if term:
            if winner == AI:
                val = 10**9
            elif winner == PLAYER:
                val = -10**9
            else:
                val = 0
        else:
            val = score_position(board, AI)

        if logger and node_id != -1:
            logger.set_value(node_id, val)
            logger.set_bounds(node_id, alpha, beta)
        return val, None

    moves = ordered_moves(valid_moves(board))

    if maximizing:
        best_val = -INF
        best_move = moves[0]
        for i, col in enumerate(moves):
            child = apply_move(board, col, AI)
            child_id = -1
            if logger and node_id != -1:
                child_id = logger.new_node(depth=logger.nodes[node_id].depth + 1, move_col=col, player_to_move=PLAYER)
                logger.add_child(node_id, child_id)

            val, _ = alphabeta(child, depth - 1, alpha, beta, False, metrics, logger, child_id)
            if val > best_val:
                best_val, best_move = val, col

            alpha = max(alpha, best_val)
            if logger and node_id != -1:
                logger.set_bounds(node_id, alpha, beta)

            if alpha >= beta:
                metrics.pruned_branches += 1
                if logger and node_id != -1:
                    remaining = moves[i+1:]
                    logger.add_pruned_placeholders(
                        parent_id=node_id,
                        depth=logger.nodes[node_id].depth + 1,
                        remaining_moves=remaining,
                        next_player=PLAYER
                    )
                break

        if logger and node_id != -1:
            logger.set_value(node_id, best_val)
            logger.set_bounds(node_id, alpha, beta)
        return best_val, best_move
    else:
        best_val = INF
        best_move = moves[0]
        for i, col in enumerate(moves):
            child = apply_move(board, col, PLAYER)
            child_id = -1
            if logger and node_id != -1:
                child_id = logger.new_node(depth=logger.nodes[node_id].depth + 1, move_col=col, player_to_move=AI)
                logger.add_child(node_id, child_id)

            val, _ = alphabeta(child, depth - 1, alpha, beta, True, metrics, logger, child_id)
            if val < best_val:
                best_val, best_move = val, col

            beta = min(beta, best_val)
            if logger and node_id != -1:
                logger.set_bounds(node_id, alpha, beta)

            if alpha >= beta:
                metrics.pruned_branches += 1
                if logger and node_id != -1:
                    remaining = moves[i+1:]
                    logger.add_pruned_placeholders(
                        parent_id=node_id,
                        depth=logger.nodes[node_id].depth + 1,
                        remaining_moves=remaining,
                        next_player=AI
                    )
                break

        if logger and node_id != -1:
            logger.set_value(node_id, best_val)
            logger.set_bounds(node_id, alpha, beta)
        return best_val, best_move

# ai choose (optionally returns logger)
def ai_choose(board, depth, algo: str, metrics: Metrics, trace: bool = False):
    metrics.reset()
    logger = TreeLogger() if trace else None

    t0 = time.perf_counter()
    if algo == "minimax":
        val, move = minimax(board, depth, True, metrics, logger, logger.root_id if logger else -1)
    else:
        val, move = alphabeta(board, depth, -INF, INF, True, metrics, logger, logger.root_id if logger else -1)
    metrics.time_sec = time.perf_counter() - t0

    if move is None:
        move = ordered_moves(valid_moves(board))[0]

    return move, logger

def export_tree(logger: TreeLogger, base_name: str, title: str):
    txt_path = f"{base_name}.txt"
    dot_path = f"{base_name}.dot"
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(logger.to_ascii())
    with open(dot_path, "w", encoding="utf-8") as f:
        f.write(logger.to_dot(title=title))
    return txt_path, dot_path

# pygame gui

WIDTH = 700
HEIGHT = 760
TOP_BAR = 130
CELL = WIDTH // COLS
RADIUS = CELL // 2 - 6

def draw_board(screen, board, font, algo, depth, metrics, status_text, compare_text):
    screen.fill((20, 20, 25))
    pygame.draw.rect(screen, (35, 35, 45), (0, 0, WIDTH, TOP_BAR))

    info1 = f"Algo: {algo.upper()} | Depth: {depth} | M=minimax A=alphabeta | +/- depth | R reset"
    info2 = f"Last move stats -> Time: {metrics.time_sec:.4f}s | Nodes: {metrics.nodes_expanded} | Leaves: {metrics.leaf_evals} | Prunes: {metrics.pruned_branches}"
    info3 = status_text
    info4 = compare_text
    info5 = "V: export trees (MM vs AB) for this position | dot -Tpng file.dot -o file.png"

    t1 = font.render(info1, True, (230, 230, 235))
    t2 = font.render(info2, True, (230, 230, 235))
    t3 = font.render(info3, True, (255, 220, 180))
    t4 = font.render(info4, True, (180, 220, 255))
    t5 = font.render(info5, True, (200, 200, 200))

    screen.blit(t1, (12, 8))
    screen.blit(t2, (12, 34))
    screen.blit(t3, (12, 60))
    screen.blit(t4, (12, 86))
    screen.blit(t5, (12, 110))

    board_y0 = TOP_BAR
    pygame.draw.rect(screen, (30, 60, 120), (0, board_y0, WIDTH, HEIGHT - TOP_BAR))

    for r in range(ROWS):
        for c in range(COLS):
            x = c * CELL + CELL // 2
            y = board_y0 + r * CELL + CELL // 2
            pygame.draw.circle(screen, (15, 15, 20), (x, y), RADIUS)
            if board[r][c] == PLAYER:
                pygame.draw.circle(screen, (220, 60, 60), (x, y), RADIUS)
            elif board[r][c] == AI:
                pygame.draw.circle(screen, (240, 210, 60), (x, y), RADIUS)

    pygame.display.update()

def col_from_mouse(x):
    return x // CELL


#Runs a quick Minimax vs Alpha-Beta comparison on the SAME board.
def small_comparison(board, depth_compare=5):
    mm_metrics = Metrics()
    ab_metrics = Metrics()

    mm_move, _ = ai_choose(board, depth_compare, "minimax", mm_metrics, trace=False)
    ab_move, _ = ai_choose(board, depth_compare, "alphabeta", ab_metrics, trace=False)

    print("\n==============================")
    print(f"SMALL COMPARISON (depth={depth_compare})")
    print("==============================")
    print(f"Minimax   -> move={mm_move} | time={mm_metrics.time_sec:.4f}s | nodes={mm_metrics.nodes_expanded} | leaves={mm_metrics.leaf_evals}")
    print(f"AlphaBeta -> move={ab_move} | time={ab_metrics.time_sec:.4f}s | nodes={ab_metrics.nodes_expanded} | leaves={ab_metrics.leaf_evals} | cutoffs={ab_metrics.pruned_branches}")
    print(f"same over? {mm_move == ab_move}")
    print("==============================\n")


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Connect Four — Minimax vs Alpha-Beta (Phase II)")
    font = pygame.font.SysFont("Arial", 18)

    board = create_board()
    turn = PLAYER
    algo = "alphabeta"
    depth = 5

    metrics = Metrics()
    status_text = "Your turn: click a column."
    compare_text = "Tip: Press V to export partial trees (VIS_DEPTH=4) with pruned branches."
    game_over = False

    draw_board(screen, board, font, algo, depth, metrics, status_text, compare_text)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_m:
                    algo = "minimax"
                    status_text = "Switched to MINIMAX."
                elif event.key == pygame.K_a:
                    algo = "alphabeta"
                    status_text = "Switched to ALPHA-BETA."
                elif event.key in (pygame.K_PLUS, pygame.K_EQUALS):
                    depth = min(8, depth + 1)
                    status_text = f"Depth increased to {depth}."
                elif event.key == pygame.K_MINUS:
                    depth = max(1, depth - 1)
                    status_text = f"Depth decreased to {depth}."
                elif event.key == pygame.K_r:
                    board = create_board()
                    turn = PLAYER
                    game_over = False
                    metrics.reset()
                    status_text = "Reset. Your turn."
                    compare_text = "Press V to export trees for this position."

                #  visualization export
                elif event.key == pygame.K_v:
                    mm_metrics = Metrics()
                    ab_metrics = Metrics()

                    mm_move, mm_logger = ai_choose(board, VIS_DEPTH, "minimax", mm_metrics, trace=True)
                    ab_move, ab_logger = ai_choose(board, VIS_DEPTH, "alphabeta", ab_metrics, trace=True)

                    mm_txt, mm_dot = export_tree(mm_logger, "tree_minimax", f"Minimax Tree (depth={VIS_DEPTH})")
                    ab_txt, ab_dot = export_tree(ab_logger, "tree_alphabeta", f"Alpha-Beta Tree (depth={VIS_DEPTH})")

                    same = (mm_move == ab_move)
                    compare_text = f"Exported: {mm_dot}, {ab_dot} | MM move={mm_move} AB move={ab_move} | sameMove={same}"
                    status_text = "Trees exported. Convert to PNG: dot -Tpng tree_alphabeta.dot -o ab.png"

                draw_board(screen, board, font, algo, depth, metrics, status_text, compare_text)

            if game_over:
                continue

            # player click
            if turn == PLAYER and event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                if my < TOP_BAR:
                    continue

                col = col_from_mouse(mx)
                if col in valid_moves(board):
                    board = apply_move(board, col, PLAYER)
                    term, winner = is_terminal(board)
                    if term:
                        game_over = True
                        if winner == PLAYER:
                            status_text = "YOU WIN! Press R to reset."
                        elif winner is None:
                            status_text = "DRAW! Press R to reset."
                        else:   
                            status_text = "AI WINS! Press R to reset."
                        draw_board(screen, board, font, algo, depth, metrics, status_text, compare_text)
                        continue

                    turn = AI
                    status_text = "AI thinking..."
                    draw_board(screen, board, font, algo, depth, metrics, status_text, compare_text)


                    ai_col, _ = ai_choose(board, depth, algo, metrics, trace=False)
                    board = apply_move(board, ai_col, AI)

                    term, winner = is_terminal(board)
                    if term:
                        game_over = True
                        if winner == PLAYER:
                            status_text = "YOU WIN! Press R to reset."
                        elif winner is None:
                            status_text = "DRAW! Press R to reset."
                        else:
                            status_text = "AI WINS! Press R to reset."
                    else:
                        turn = PLAYER
                        status_text = "Your turn: click a column."

                    draw_board(screen, board, font, algo, depth, metrics, status_text, compare_text)

    pygame.quit()


if __name__ == "__main__":
    print("Controls:")
    print("  Click: play move")
    print("  A: Alpha-Beta | M: Minimax")
    print("  + / - : change depth (1..8)")
    print("  R: reset")
    print("  V: export partial trees (depth=4) as tree_minimax.dot / tree_alphabeta.dot")

    initial_board = create_board()
    small_comparison(initial_board, depth_compare=5)

    main()

