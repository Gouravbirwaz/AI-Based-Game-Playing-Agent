import pygame
import sys
import math
import random
import time
import copy

# Colors (Catppuccin Mocha Palette - Premium Dark Theme)
CLR_BG = (17, 17, 27)      # Crust
CLR_BOARD = (30, 31, 46)   # Surface0
CLR_EMPTY = (24, 24, 37)   # Mantle
CLR_PLAYER1 = (249, 226, 175)  # Yellow
CLR_PLAYER2 = (243, 139, 168)  # Red
CLR_HUD = (180, 190, 254)      # Lavender
CLR_TEXT = (205, 214, 244)     # Text
CLR_ACCENT = (137, 180, 250)   # Blue
CLR_WINNER = (166, 227, 161)   # Green

# Constants
ROWS = 6
COLS = 7
SQUARESIZE = 100
WIDTH = COLS * SQUARESIZE
HEIGHT = (ROWS + 1) * SQUARESIZE
DASHBOARD_WIDTH = 350
SIZE = (WIDTH + DASHBOARD_WIDTH, HEIGHT)
RADIUS = int(SQUARESIZE / 2 - 8)

class Connect4Game:
    def __init__(self):
        self.rows = ROWS
        self.cols = COLS
        self.board = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.current_player = 1  # 1 for Human, 2 for AI
        self.game_over = False
        self.winner = None
        self.last_move = None

    def is_valid_move(self, col):
        return not self.game_over and 0 <= col < self.cols and self.board[0][col] == 0

    def make_move(self, col):
        if not self.is_valid_move(col):
            return False

        for r in range(self.rows - 1, -1, -1):
            if self.board[r][col] == 0:
                self.board[r][col] = self.current_player
                self.last_move = (r, col)
                if self.check_win(r, col):
                    self.game_over = True
                    self.winner = self.current_player
                elif self.is_board_full():
                    self.game_over = True
                    self.winner = 0  # Draw
                else:
                    self.current_player = 2 if self.current_player == 1 else 1
                return True
        return False

    def check_win(self, row, col):
        player = self.board[row][col]
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

        for dr, dc in directions:
            count = 1
            # Forward
            for i in range(1, 4):
                r, c = row + dr * i, col + dc * i
                if 0 <= r < self.rows and 0 <= c < self.cols and self.board[r][c] == player:
                    count += 1
                else:
                    break
            # Backward
            for i in range(1, 4):
                r, c = row - dr * i, col - dc * i
                if 0 <= r < self.rows and 0 <= c < self.cols and self.board[r][c] == player:
                    count += 1
                else:
                    break
            if count >= 4:
                return True
        return False

    def is_board_full(self):
        return all(self.board[0][c] != 0 for c in range(self.cols))

    def get_valid_moves(self):
        return [c for c in range(self.cols) if self.board[0][c] == 0]

    def clone(self):
        new_game = Connect4Game()
        new_game.board = [row[:] for row in self.board]
        new_game.current_player = self.current_player
        new_game.game_over = self.game_over
        new_game.winner = self.winner
        return new_game

class Connect4AI:
    def __init__(self, player_ai=2, player_human=1):
        self.player_ai = player_ai
        self.player_human = player_human
        self.nodes_visited = 0

    def evaluate_window(self, window, player):
        score = 0
        opponent = self.player_human if player == self.player_ai else self.player_ai
        
        player_count = window.count(player)
        empty_count = window.count(0)
        opponent_count = window.count(opponent)

        if player_count == 4:
            score += 10000
        elif player_count == 3 and empty_count == 1:
            score += 100
        elif player_count == 2 and empty_count == 2:
            score += 10

        if opponent_count == 3 and empty_count == 1:
            score -= 80  # Block opponent threat

        return score

    def score_position(self, board, player):
        score = 0
        rows = ROWS
        cols = COLS

        # Center Column Preference (Heuristic weight)
        center_col = cols // 2
        center_array = [board[r][center_col] for r in range(rows)]
        center_count = center_array.count(player)
        score += center_count * 3

        # Horizontal
        for r in range(rows):
            row_array = board[r]
            for c in range(cols - 3):
                window = row_array[c:c+4]
                score += self.evaluate_window(window, player)

        # Vertical
        for c in range(cols):
            col_array = [board[r][c] for r in range(rows)]
            for r in range(rows - 3):
                window = col_array[r:r+4]
                score += self.evaluate_window(window, player)

        # Positive Diagonal
        for r in range(rows - 3):
            for c in range(cols - 3):
                window = [board[r+i][c+i] for i in range(4)]
                score += self.evaluate_window(window, player)

        # Negative Diagonal
        for r in range(3, rows):
            for c in range(cols - 3):
                window = [board[r-i][c+i] for i in range(4)]
                score += self.evaluate_window(window, player)

        return score

    def evaluate(self, board):
        score = self.score_position(board, self.player_ai)
        score -= self.score_position(board, self.player_human)
        return score

    def is_terminal_node(self, game):
        return game.game_over or not game.get_valid_moves()

    def alpha_beta(self, game, depth, alpha, beta, is_maximizing):
        self.nodes_visited += 1
        if depth == 0 or self.is_terminal_node(game):
            if game.game_over:
                if game.winner == self.player_ai: return 1000000
                if game.winner == self.player_human: return -1000000
                return 0
            return self.evaluate(game.board)

        valid_moves = game.get_valid_moves()
        # Move ordering (center moves first are usually better)
        valid_moves.sort(key=lambda x: abs(x - 3))

        if is_maximizing:
            value = -math.inf
            for col in valid_moves:
                next_game = game.clone()
                next_game.make_move(col)
                value = max(value, self.alpha_beta(next_game, depth - 1, alpha, beta, False))
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return value
        else:
            value = math.inf
            for col in valid_moves:
                next_game = game.clone()
                next_game.make_move(col)
                value = min(value, self.alpha_beta(next_game, depth - 1, alpha, beta, True))
                beta = min(beta, value)
                if alpha >= beta:
                    break
            return value

    def get_best_move(self, game, depth):
        start_time = time.time()
        self.nodes_visited = 0
        best_score = -math.inf
        valid_moves = game.get_valid_moves()
        
        if not valid_moves: return None, 0, 0, 0
        
        random.shuffle(valid_moves)
        valid_moves.sort(key=lambda x: abs(x - 3))
        
        best_move = valid_moves[0]
        
        for col in valid_moves:
            next_game = game.clone()
            next_game.make_move(col)
            score = self.alpha_beta(next_game, depth - 1, -math.inf, math.inf, False)
            if score > best_score:
                best_score = score
                best_move = col

        end_time = time.time()
        return best_move, best_score, self.nodes_visited, (end_time - start_time) * 1000

class Connect4UI:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(SIZE)
        pygame.display.set_caption("Connect-4 Neural Agent")
        
        try:
            self.font_title = pygame.font.SysFont("Outfit", 42, bold=True)
            self.font_main = pygame.font.SysFont("Outfit", 26)
            self.font_sub = pygame.font.SysFont("Outfit", 18)
        except:
            self.font_title = pygame.font.SysFont("Arial", 42, bold=True)
            self.font_main = pygame.font.SysFont("Arial", 26)
            self.font_sub = pygame.font.SysFont("Arial", 18)
            
        self.game = Connect4Game()
        self.ai = Connect4AI()
        self.ai_stats = None
        self.depth = 5
        self.clock = pygame.time.Clock()
        self.anim_piece = None # (col, start_y, target_y, color)

    def draw_glass_rect(self, rect, color, alpha=150):
        s = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        s.fill((*color, alpha))
        self.screen.blit(s, (rect.x, rect.y))
        pygame.draw.rect(self.screen, color, rect, 2)

    def draw_board(self, hover_col=None):
        self.screen.fill(CLR_BG)
        
        # Sidebar Background
        sidebar_rect = pygame.Rect(WIDTH, 0, DASHBOARD_WIDTH, HEIGHT)
        self.draw_glass_rect(sidebar_rect, CLR_BOARD, 200)

        # Header
        y_off = 40
        title_surf = self.font_title.render("CONNECT-4 AI", True, CLR_HUD)
        self.screen.blit(title_surf, (WIDTH + 30, y_off))
        
        # Status Card
        y_off += 90
        status_rect = pygame.Rect(WIDTH + 20, y_off, DASHBOARD_WIDTH - 40, 80)
        self.draw_glass_rect(status_rect, CLR_EMPTY, 255)
        
        status_msg = "YOUR TURN" if self.game.current_player == 1 else "AI IS THINKING..."
        status_color = CLR_ACCENT if self.game.current_player == 1 else CLR_PLAYER2
        
        if self.game.game_over:
            if self.game.winner == 1: 
                status_msg = "HUMAN VICTORIOUS!"
                status_color = CLR_WINNER
            elif self.game.winner == 2: 
                status_msg = "AI SUPREME!"
                status_color = CLR_PLAYER2
            else: 
                status_msg = "STALEMATE (DRAW)"
                status_color = CLR_TEXT
        
        msg_surf = self.font_main.render(status_msg, True, status_color)
        self.screen.blit(msg_surf, (WIDTH + 45, y_off + 25))

        # AI Metrics Section
        y_off += 120
        metrics_header = self.font_main.render("Agent Performance:", True, CLR_TEXT)
        self.screen.blit(metrics_header, (WIDTH + 30, y_off))
        
        y_off += 45
        metrics_rect = pygame.Rect(WIDTH + 20, y_off, DASHBOARD_WIDTH - 40, 160)
        self.draw_glass_rect(metrics_rect, CLR_EMPTY, 100)
        
        if self.ai_stats:
            m_y = y_off + 20
            met_nodes = f"Nodes Evaluated: {self.ai_stats['nodes']:,}"
            met_time = f"Inference Time: {self.ai_stats['time']:.2f} ms"
            met_score = f"Current Score: {self.ai_stats['score']}"
            met_depth = f"Search Depth: {self.depth}"
            
            self.screen.blit(self.font_sub.render(met_nodes, True, CLR_TEXT), (WIDTH + 40, m_y))
            self.screen.blit(self.font_sub.render(met_time, True, CLR_TEXT), (WIDTH + 40, m_y + 30))
            self.screen.blit(self.font_sub.render(met_score, True, CLR_TEXT), (WIDTH + 40, m_y + 60))
            self.screen.blit(self.font_sub.render(met_depth, True, CLR_TEXT), (WIDTH + 40, m_y + 90))
        else:
            self.screen.blit(self.font_sub.render("Waiting for first move...", True, CLR_BOARD), (WIDTH + 40, y_off + 60))

        # Bottom Instructions
        y_off = HEIGHT - 80
        footer_text = "R: New Game | Q: Exit | 1-9: Change Depth"
        self.screen.blit(self.font_sub.render(footer_text, True, CLR_HUD), (WIDTH + 30, y_off))

        # Render Grid
        for c in range(COLS):
            for r in range(ROWS):
                rect = pygame.Rect(c*SQUARESIZE, (r+1)*SQUARESIZE, SQUARESIZE, SQUARESIZE)
                pygame.draw.rect(self.screen, CLR_BOARD, rect)
                
                # Board hole (shadow effect)
                hole_pos = (int(c*SQUARESIZE+SQUARESIZE/2), int((r+1)*SQUARESIZE+SQUARESIZE/2))
                pygame.draw.circle(self.screen, (10, 10, 15), hole_pos, RADIUS + 2)
                
                # Piece
                player = self.game.board[r][c]
                if player != 0:
                    color = CLR_PLAYER1 if player == 1 else CLR_PLAYER2
                    # Double circle for 3D effect
                    pygame.draw.circle(self.screen, color, hole_pos, RADIUS)
                    # Shine
                    pygame.draw.circle(self.screen, (255, 255, 255), (hole_pos[0]-12, hole_pos[1]-12), RADIUS//4, 0)
                else:
                    pygame.draw.circle(self.screen, CLR_EMPTY, hole_pos, RADIUS)

        # Hover Guide
        if hover_col is not None and not self.game.game_over and self.game.current_player == 1:
            hover_pos = (int(hover_col*SQUARESIZE+SQUARESIZE/2), int(SQUARESIZE/2))
            # Glowing hover
            s = pygame.Surface((SQUARESIZE, SQUARESIZE), pygame.SRCALPHA)
            pygame.draw.circle(s, (*CLR_PLAYER1, 60), (SQUARESIZE//2, SQUARESIZE//2), RADIUS + 10)
            self.screen.blit(s, (hover_col*SQUARESIZE, 0))
            pygame.draw.circle(self.screen, CLR_PLAYER1, hover_pos, RADIUS)
            pygame.draw.circle(self.screen, (255, 255, 255), (hover_pos[0]-12, hover_pos[1]-12), RADIUS//4, 0)

        pygame.display.flip()

    def run(self):
        hover_col = None
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.MOUSEMOTION:
                    posx = event.pos[0]
                    if posx < WIDTH:
                        hover_col = posx // SQUARESIZE
                    else:
                        hover_col = None

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if not self.game.game_over and self.game.current_player == 1:
                        posx = event.pos[0]
                        if posx < WIDTH:
                            col = posx // SQUARESIZE
                            if self.game.make_move(col):
                                # Move was successful
                                pass

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.game = Connect4Game()
                        self.ai_stats = None
                    if event.key == pygame.K_q:
                        pygame.quit()
                        sys.exit()
                    # Change depth dynamically
                    if pygame.K_1 <= event.key <= pygame.K_9:
                        self.depth = event.key - pygame.K_0

            # AI move
            if not self.game.game_over and self.game.current_player == 2:
                self.draw_board() # Show the thinking status
                move, score, nodes, duration = self.ai.get_best_move(self.game, self.depth)
                self.ai_stats = {'score': score, 'nodes': nodes, 'time': duration}
                if move is not None:
                    self.game.make_move(move)

            self.draw_board(hover_col)
            self.clock.tick(60)

if __name__ == "__main__":
    ui = Connect4UI()
    ui.run()
