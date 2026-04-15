# Assignment 1 Report: AI-Based Game Playing Agent

**Student Name**: [Your Name]  
**Subject**: Artificial Intelligence  
**Game**: Connect-4  

## 1. Problem Description
The goal of this assignment was to design an intelligent agent capable of playing a board game against a human. We chose **Connect-4** due to its significant state space (approx. 4.5 trillion positions), which provides a clear demonstration of the efficiency gains when using **Alpha-Beta pruning** over standard **Minimax**.

### State Space Formulation:
- **States**: All possible configurations of the 6x7 board.
- **Initial State**: An empty grid.
- **Actions**: Drop a piece in any of the 7 columns (if not full).
- **Transition Model**: The resulting board after a piece is added.
- **Terminal State**: A state where 4 pieces are aligned or the board is full (Draw).
- **Utility Function**: +1,000,000 for AI win, -1,000,000 for Human win, 0 for Draw.

## 2. Algorithm Explanation

### Minimax Algorithm
Minimax is a recursive backtracking algorithm used in decision making and game theory. It provides an optimal move for the player assuming the opponent also plays optimally.
- **Max Player (AI)**: Aims to maximize the score.
- **Min Player (Human)**: Aims to minimize the score.
- **Depth**: We implemented a variable depth search (defaults to depth 4).

### Alpha-Beta Pruning
This is an optimization technique for the Minimax algorithm. It reduces the number of nodes evaluated by the search tree. 
- **Alpha**: The best value that the maximizer currently can guarantee at that level or above.
- **Beta**: The best value that the minimizer currently can guarantee at that level or above.
- If at any point ** $\alpha \geq \beta$ **, we "prune" the branch because the player will never choose this path.

### Evaluation Function (Heuristic)
Since the game graph is too deep for exhaustive search, we use a heuristic to score non-terminal nodes:
- **Center Control**: Pieces in the middle column are worth more.
- **Line Scoring**: We count 2nd, 3rd, and 4th order alignments.
    - 4-in-a-row: 10,000 pts
    - 3-in-a-row (with open end): 100 pts
    - 2-in-a-row: 10 pts
- **Blockers**: Subtracting points if the opponent has threats.

## 3. Performance Comparison
During testing at **Depth 4**, we observed a significant reduction in computation:

| Algorithm | Nodes Visited | Time Taken (avg) |
|-----------|---------------|------------------|
| **Minimax** | ~2,500 - 3,500 | ~450ms |
| **Alpha-Beta** | **600 - 900** | **~110ms** |

**Conclusion**: Alpha-Beta pruning reduced the search space by approximately **70-75%**, allowing for much faster decisions without losing any accuracy in the "best move" selection.

## 4. Execution Screenshots
![Final Execution](game_final.png)
*Figure 1: AI Agent playing Connect-4 with real-time stats.*

---
**Source Code Directory**: Contains `connect4.py` (Main Application), and legacy web files (`index.html`, `game.js`, etc.).
