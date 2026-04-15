/**
 * Main Web Interface Logic
 * Connects the Game, AI, and DOM.
 */

document.addEventListener('DOMContentLoaded', () => {
    const game = new Connect4Game();
    const ai = new Connect4AI(game);
    const boardElement = document.getElementById('board');
    const statusElement = document.getElementById('status');
    const nodesElement = document.getElementById('nodesVisited');
    const timeElement = document.getElementById('timeTaken');
    const scoreElement = document.getElementById('moveScore');
    const algoNameElement = document.getElementById('algoName');
    const pruningIndicator = document.getElementById('pruningStatus');
    const useAlphaBetaCheckbox = document.getElementById('useAlphaBeta');
    const difficultySelect = document.getElementById('difficulty');
    const resetBtn = document.getElementById('resetBtn');

    // Create board cells
    function createBoard() {
        boardElement.innerHTML = '';
        for (let r = 0; r < game.rows; r++) {
            for (let c = 0; c < game.cols; c++) {
                const cell = document.createElement('div');
                cell.className = 'cell';
                cell.dataset.col = c;
                cell.dataset.row = r;
                cell.onclick = () => handleMove(c);
                cell.onmouseenter = () => highlightColumn(c);
                cell.onmouseleave = () => clearHighlights();
                boardElement.appendChild(cell);
            }
        }
    }

    function highlightColumn(col) {
        if (game.gameOver || game.currentPlayer !== 1) return;

        const cells = boardElement.getElementsByClassName('cell');
        // Find landing row for ghost piece
        let landingRow = -1;
        for (let r = game.rows - 1; r >= 0; r--) {
            if (game.board[r][col] === 0) {
                landingRow = r;
                break;
            }
        }

        for (let i = 0; i < cells.length; i++) {
            const cell = cells[i];
            const c = parseInt(cell.dataset.col);
            const r = parseInt(cell.dataset.row);
            
            if (c === col) {
                cell.classList.add('hovered-column');
                if (r === landingRow) {
                    const ghost = document.createElement('div');
                    ghost.className = 'ghost-piece';
                    cell.appendChild(ghost);
                }
            }
        }
    }

    function clearHighlights() {
        const cells = boardElement.getElementsByClassName('cell');
        for (const cell of cells) {
            cell.classList.remove('hovered-column');
            const ghost = cell.querySelector('.ghost-piece');
            if (ghost) cell.removeChild(ghost);
        }
    }

    function updateBoard() {
        const cells = boardElement.getElementsByClassName('cell');
        for (let r = 0; r < game.rows; r++) {
            for (let c = 0; c < game.cols; c++) {
                const index = r * game.cols + c;
                const value = game.board[r][c];
                const cell = cells[index];
                
                // Remove existing pieces
                const existingPiece = cell.querySelector('.piece');
                if (existingPiece) {
                    const pieceValue = existingPiece.dataset.value;
                    if (parseInt(pieceValue) !== value) {
                        cell.removeChild(existingPiece);
                    } else continue;
                }

                if (value !== 0) {
                    const piece = document.createElement('div');
                    piece.className = `piece ${value === 1 ? 'player-piece' : 'ai-piece'}`;
                    piece.dataset.value = value;
                    cell.appendChild(piece);
                }
            }
        }
    }

    async function handleMove(col) {
        if (game.gameOver || game.currentPlayer !== 1) return;

        if (game.makeMove(col)) {
            clearHighlights();
            updateBoard();
            checkGameState();

            if (!game.gameOver) {
                statusElement.innerText = "AI is thinking...";
                // Small delay to allow UI to update
                setTimeout(triggerAIMove, 500);
            }
        }
    }

    function triggerAIMove() {
        const depth = parseInt(difficultySelect.value);
        const useAlphaBeta = useAlphaBetaCheckbox.checked;

        const result = ai.getBestMove(game, depth, useAlphaBeta);
        
        // Update stats
        nodesElement.innerText = result.nodes.toLocaleString();
        timeElement.innerText = `${result.time.toFixed(2)}ms`;
        scoreElement.innerText = result.score;
        algoNameElement.innerText = useAlphaBeta ? "Alpha-Beta" : "Minimax";

        game.makeMove(result.move);
        updateBoard();
        checkGameState();
        
        if (!game.gameOver) {
            statusElement.innerText = "Your Turn (Cyan)";
        }
    }

    function checkGameState() {
        if (game.gameOver) {
            if (game.winner === 1) {
                statusElement.innerText = "🎉 YOU WIN!";
                statusElement.style.color = "var(--primary-glow)";
            } else if (game.winner === 2) {
                statusElement.innerText = "🤖 AI WINS!";
                statusElement.style.color = "var(--secondary-glow)";
            } else {
                statusElement.innerText = "🤝 IT'S A DRAW!";
                statusElement.style.color = "#888";
            }
        }
    }

    resetBtn.onclick = () => {
        game.reset();
        createBoard();
        statusElement.innerText = "Your Turn (Cyan)";
        statusElement.style.color = "#fff";
        nodesElement.innerText = "0";
        timeElement.innerText = "0ms";
        scoreElement.innerText = "0";
    };

    useAlphaBetaCheckbox.onchange = (e) => {
        if (e.target.checked) {
            pruningIndicator.innerText = "Alpha-Beta Pruning ON";
            pruningIndicator.className = "pruning-indicator on";
        } else {
            pruningIndicator.innerText = "Alpha-Beta Pruning OFF";
            pruningIndicator.className = "pruning-indicator off";
        }
    };

    // Initialize
    createBoard();
});
