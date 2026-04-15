/**
 * Game Logic for Connect-4
 * Handles board state, move validation, and win detection.
 */

class Connect4Game {
    constructor() {
        this.rows = 6;
        this.cols = 7;
        this.board = Array(this.rows).fill(null).map(() => Array(this.cols).fill(0));
        this.currentPlayer = 1; // 1 for Human, 2 for AI
        this.gameOver = false;
        this.winner = null;
    }

    reset() {
        this.board = Array(this.rows).fill(null).map(() => Array(this.cols).fill(0));
        this.currentPlayer = 1;
        this.gameOver = false;
        this.winner = null;
    }

    isValidMove(col) {
        return !this.gameOver && col >= 0 && col < this.cols && this.board[0][col] === 0;
    }

    makeMove(col) {
        if (!this.isValidMove(col)) return false;

        for (let r = this.rows - 1; r >= 0; r--) {
            if (this.board[r][col] === 0) {
                this.board[r][col] = this.currentPlayer;
                if (this.checkWin(r, col)) {
                    this.gameOver = true;
                    this.winner = this.currentPlayer;
                } else if (this.isBoardFull()) {
                    this.gameOver = true;
                    this.winner = 0; // Draw
                } else {
                    this.currentPlayer = this.currentPlayer === 1 ? 2 : 1;
                }
                return true;
            }
        }
        return false;
    }

    checkWin(row, col) {
        const player = this.board[row][col];
        const directions = [
            [0, 1],  // Horizontal
            [1, 0],  // Vertical
            [1, 1],  // Diagonal (down-right)
            [1, -1]  // Diagonal (down-left)
        ];

        for (const [dr, dc] of directions) {
            let count = 1;
            
            // Check forward
            for (let i = 1; i < 4; i++) {
                const r = row + dr * i;
                const c = col + dc * i;
                if (r >= 0 && r < this.rows && c >= 0 && c < this.cols && this.board[r][c] === player) {
                    count++;
                } else break;
            }

            // Check backward
            for (let i = 1; i < 4; i++) {
                const r = row - dr * i;
                const c = col - dc * i;
                if (r >= 0 && r < this.rows && c >= 0 && c < this.cols && this.board[r][c] === player) {
                    count++;
                } else break;
            }

            if (count >= 4) return true;
        }
        return false;
    }

    isBoardFull() {
        return this.board[0].every(cell => cell !== 0);
    }

    getValidMoves() {
        const moves = [];
        for (let c = 0; c < this.cols; c++) {
            if (this.board[0][c] === 0) moves.push(c);
        }
        return moves;
    }

    // Clone for AI simulation
    clone() {
        const newGame = new Connect4Game();
        newGame.board = this.board.map(row => [...row]);
        newGame.currentPlayer = this.currentPlayer;
        newGame.gameOver = this.gameOver;
        newGame.winner = this.winner;
        return newGame;
    }
}

// Export for common use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = Connect4Game;
} else {
    window.Connect4Game = Connect4Game;
}
