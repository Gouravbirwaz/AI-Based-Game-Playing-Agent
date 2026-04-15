/**
 * AI Logic for Connect-4
 * Implements Minimax and Alpha-Beta Pruning.
 */

class Connect4AI {
    constructor(game) {
        this.game = game;
        this.nodesVisited = 0;
        this.playerAI = 2;
        this.playerHuman = 1;
    }

    // Heuristic Evaluation Function
    evaluate(board) {
        let score = 0;

        // Prioritize center column
        const centerCol = Math.floor(board[0].length / 2);
        const centerCount = board.map(row => row[centerCol]).filter(cell => cell === this.playerAI).length;
        score += centerCount * 3;

        // Check horizontal, vertical, and diagonals
        score += this.scorePosition(board, this.playerAI);
        score -= this.scorePosition(board, this.playerHuman);

        return score;
    }

    scorePosition(board, player) {
        let score = 0;
        const rows = board.length;
        const cols = board[0].length;

        // Horizontal
        for (let r = 0; r < rows; r++) {
            for (let c = 0; c < cols - 3; c++) {
                score += this.evaluateWindow([board[r][c], board[r][c + 1], board[r][c + 2], board[r][c + 3]], player);
            }
        }

        // Vertical
        for (let c = 0; c < cols; c++) {
            for (let r = 0; r < rows - 3; r++) {
                score += this.evaluateWindow([board[r][c], board[r + 1][c], board[r + 2][c], board[r + 3][c]], player);
            }
        }

        // Positive Diagonal
        for (let r = 0; r < rows - 3; r++) {
            for (let c = 0; c < cols - 3; c++) {
                score += this.evaluateWindow([board[r][c], board[r + 1][c + 1], board[r + 2][c + 2], board[r + 3][c + 3]], player);
            }
        }

        // Negative Diagonal
        for (let r = 3; r < rows; r++) {
            for (let c = 0; c < cols - 3; c++) {
                score += this.evaluateWindow([board[r][c], board[r - 1][c + 1], board[r - 2][c + 2], board[r - 3][c + 3]], player);
            }
        }

        return score;
    }

    evaluateWindow(window, player) {
        let score = 0;
        const opponent = player === 1 ? 2 : 1;

        const playerCount = window.filter(cell => cell === player).length;
        const emptyCount = window.filter(cell => cell === 0).length;
        const opponentCount = window.filter(cell => cell === opponent).length;

        if (playerCount === 4) score += 10000;
        else if (playerCount === 3 && emptyCount === 1) score += 100;
        else if (playerCount === 2 && emptyCount === 2) score += 10;

        if (opponentCount === 3 && emptyCount === 1) score -= 80; // Block opponent

        return score;
    }

    isTerminalNode(game) {
        return game.gameOver || game.getValidMoves().length === 0;
    }

    // Minimax Algorithm
    minimax(game, depth, isMaximizing) {
        this.nodesVisited++;
        if (depth === 0 || this.isTerminalNode(game)) {
            if (game.gameOver) {
                if (game.winner === this.playerAI) return 1000000;
                if (game.winner === this.playerHuman) return -1000000;
                return 0; // Draw
            }
            return this.evaluate(game.board);
        }

        const validMoves = game.getValidMoves();
        if (isMaximizing) {
            let value = -Infinity;
            for (const col of validMoves) {
                const nextGame = game.clone();
                nextGame.makeMove(col);
                value = Math.max(value, this.minimax(nextGame, depth - 1, false));
            }
            return value;
        } else {
            let value = Infinity;
            for (const col of validMoves) {
                const nextGame = game.clone();
                nextGame.makeMove(col);
                value = Math.min(value, this.minimax(nextGame, depth - 1, true));
            }
            return value;
        }
    }

    // Alpha-Beta Pruning
    alphaBeta(game, depth, alpha, beta, isMaximizing) {
        this.nodesVisited++;
        if (depth === 0 || this.isTerminalNode(game)) {
            if (game.gameOver) {
                if (game.winner === this.playerAI) return 1000000;
                if (game.winner === this.playerHuman) return -1000000;
                return 0;
            }
            return this.evaluate(game.board);
        }

        const validMoves = game.getValidMoves();
        
        // Move ordering: try center columns first to potentially trigger more pruning
        validMoves.sort((a,b) => Math.abs(a - 3) - Math.abs(b - 3));

        if (isMaximizing) {
            let value = -Infinity;
            for (const col of validMoves) {
                const nextGame = game.clone();
                nextGame.makeMove(col);
                value = Math.max(value, this.alphaBeta(nextGame, depth - 1, alpha, beta, false));
                alpha = Math.max(alpha, value);
                if (alpha >= beta) break; // Beta cut-off
            }
            return value;
        } else {
            let value = Infinity;
            for (const col of validMoves) {
                const nextGame = game.clone();
                nextGame.makeMove(col);
                value = Math.min(value, this.alphaBeta(nextGame, depth - 1, alpha, beta, true));
                beta = Math.min(beta, value);
                if (alpha >= beta) break; // Alpha cut-off
            }
            return value;
        }
    }

    getBestMove(game, depth, useAlphaBeta = true) {
        const startTime = performance.now();
        this.nodesVisited = 0;
        
        let bestScore = -Infinity;
        let bestMove = -1;
        const validMoves = game.getValidMoves();
        
        // Shuffle moves to add variety if scores are equal
        validMoves.sort(() => Math.random() - 0.5);
        validMoves.sort((a,b) => Math.abs(a - 3) - Math.abs(b - 3));

        for (const col of validMoves) {
            const nextGame = game.clone();
            nextGame.makeMove(col);
            
            let score;
            if (useAlphaBeta) {
                score = this.alphaBeta(nextGame, depth - 1, -Infinity, Infinity, false);
            } else {
                score = this.minimax(nextGame, depth - 1, false);
            }

            if (score > bestScore) {
                bestScore = score;
                bestMove = col;
            }
        }

        const timeTaken = performance.now() - startTime;
        return { move: bestMove, score: bestScore, nodes: this.nodesVisited, time: timeTaken };
    }
}

// Export for common use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = Connect4AI;
} else {
    window.Connect4AI = Connect4AI;
}
