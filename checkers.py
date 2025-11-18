import tkinter as tk
from tkinter import simpledialog
import random
import time

# --- Constants ---
# A more modern, stylish theme
THEME = {
    "light_square": "#919589",
    "dark_square": "#7E2A2A",
    "highlight_color": "#6EDA2F",
    "font": ("Helvetica", 38)
}

# A cleaner, more modern set of Unicode pieces
PIECES = {
    'r': '\u265C', 'n': '\u265E', 'b': '\u265D', 'q': '\u265B', 'k': '\u265A', 'p': '\u265F',
    'R': '\u2656', 'N': '\u2658', 'B': '\u2657', 'Q': '\u2655', 'K': '\u2654', 'P': '\u2659'
}

# Assign a value to each piece for AI evaluation.
PIECE_VALUES = {
    'p': 100, 'n': 320, 'b': 330, 'r': 500, 'q': 900, 'k': 20000
}

# --- AI Configuration ---
SEARCH_DEPTH = 3 # How many moves ahead the AI will think.
REPETITION_PENALTY = 100 # Penalty for repeating a board state.

# --- Piece-Square Tables for Positional Evaluation ---
PST = {
    'p': [
        [0,  0,  0,  0,  0,  0,  0,  0],
        [50, 50, 50, 50, 50, 50, 50, 50],
        [10, 10, 20, 30, 30, 20, 10, 10],
        [5,  5, 10, 25, 25, 10,  5,  5],
        [0,  0,  0, 20, 20,  0,  0,  0],
        [5, -5,-10,  0,  0,-10, -5,  5],
        [5, 10, 10,-20,-20, 10, 10,  5],
        [0,  0,  0,  0,  0,  0,  0,  0]
    ],
    'n': [
        [-50,-40,-30,-30,-30,-30,-40,-50],
        [-40,-20,  0,  0,  0,  0,-20,-40],
        [-30,  0, 10, 15, 15, 10,  0,-30],
        [-30,  5, 15, 20, 20, 15,  5,-30],
        [-30,  0, 15, 20, 20, 15,  0,-30],
        [-30,  5, 10, 15, 15, 10,  5,-30],
        [-40,-20,  0,  5,  5,  0,-20,-40],
        [-50,-40,-30,-30,-30,-30,-40,-50]
    ],
    'b': [
        [-20,-10,-10,-10,-10,-10,-10,-20],
        [-10,  0,  0,  0,  0,  0,  0,-10],
        [-10,  0,  5, 10, 10,  5,  0,-10],
        [-10,  5,  5, 10, 10,  5,  5,-10],
        [-10,  0, 10, 10, 10, 10,  0,-10],
        [-10, 10, 10, 10, 10, 10, 10,-10],
        [-10,  5,  0,  0,  0,  0,  5,-10],
        [-20,-10,-10,-10,-10,-10,-10,-20]
    ],
    'r': [
        [0,  0,  0,  0,  0,  0,  0,  0],
        [5, 10, 10, 10, 10, 10, 10,  5],
        [-5,  0,  0,  0,  0,  0,  0, -5],
        [-5,  0,  0,  0,  0,  0,  0, -5],
        [-5,  0,  0,  0,  0,  0,  0, -5],
        [-5,  0,  0,  0,  0,  0,  0, -5],
        [-5,  0,  0,  0,  0,  0,  0, -5],
        [0,  0,  0,  5,  5,  0,  0,  0]
    ],
    'q': [
        [-20,-10,-10, -5, -5,-10,-10,-20],
        [-10,  0,  0,  0,  0,  0,  0,-10],
        [-10,  0,  5,  5,  5,  5,  0,-10],
        [-5,  0,  5,  5,  5,  5,  0, -5],
        [0,  0,  5,  5,  5,  5,  0, -5],
        [-10,  5,  5,  5,  5,  5,  0,-10],
        [-10,  0,  5,  0,  0,  0,  0,-10],
        [-20,-10,-10, -5, -5,-10,-10,-20]
    ],
    'k': [
        [-30,-40,-40,-50,-50,-40,-40,-30],
        [-30,-40,-40,-50,-50,-40,-40,-30],
        [-30,-40,-40,-50,-50,-40,-40,-30],
        [-30,-40,-40,-50,-50,-40,-40,-30],
        [-20,-30,-30,-40,-40,-30,-30,-20],
        [-10,-20,-20,-20,-20,-20,-20,-10],
        [20, 20,  0,  0,  0,  0, 20, 20],
        [20, 30, 10,  0,  0, 10, 30, 20]
    ]
}

class ColorSelectionDialog(simpledialog.Dialog):
    """A dialog to let the user choose their color."""
    def body(self, master):
        self.title("Choose Your Color")
        master.config(bg=THEME["light_square"])
        tk.Label(master, text="Choose your color:", bg=THEME["light_square"], font=("Helvetica", 12)).pack(pady=10)
        self.result = None
        return None # No initial focus

    def buttonbox(self):
        box = tk.Frame(self, bg=THEME["light_square"])
        
        white_button = tk.Button(box, text="White", width=10, command=lambda: self.ok('white'), 
                                 bg=THEME["dark_square"], fg="white", font=("Helvetica", 10, "bold"), relief="flat")
        white_button.pack(side=tk.LEFT, padx=10, pady=10)
        
        black_button = tk.Button(box, text="Black", width=10, command=lambda: self.ok('black'),
                                 bg=THEME["dark_square"], fg="white", font=("Helvetica", 10, "bold"), relief="flat")
        black_button.pack(side=tk.LEFT, padx=10, pady=10)

        self.bind("<Return>", lambda event: self.ok('white')) # Default to white on Enter

        box.pack()

    def ok(self, color):
        self.result = color
        super().ok()

class ChessGame(tk.Frame):
    """
    Main class for the Chess Game application.
    It inherits from tkinter.Frame and holds all the game logic and UI.
    """
    def __init__(self, master, player_color='white'):
        super().__init__(master)
        self.master = master
        self.master.title("Chess")

        # --- Game State Variables ---
        self.board = self.setup_board()
        self.player_color = player_color
        self.board_flipped = (self.player_color == 'black')
        self.current_turn = 'white'
        self.selected_piece_pos = None
        self.legal_moves = []
        self.game_over = False
        self.winner = None
        self.history = [] # To track board states and prevent repetition

        # --- UI Setup ---
        self.square_size = 80
        canvas_size = 8 * self.square_size
        self.canvas = tk.Canvas(self, width=canvas_size, height=canvas_size, borderwidth=0, highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_square_click)

        self.draw_board()

        # If player is black, computer (white) moves first
        if self.current_turn != self.player_color:
            self.after(500, self.computer_move)

    def setup_board(self):
        """Initializes the board with pieces in their starting positions."""
        board = [
            ['r', 'n', 'b', 'q', 'k', 'b', 'n', 'r'],
            ['p', 'p', 'p', 'p', 'p', 'p', 'p', 'p'],
            [' ', ' ', ' ', ' ', ' ', ' ', ' ', ' '],
            [' ', ' ', ' ', ' ', ' ', ' ', ' ', ' '],
            [' ', ' ', ' ', ' ', ' ', ' ', ' ', ' '],
            [' ', ' ', ' ', ' ', ' ', ' ', ' ', ' '],
            ['P', 'P', 'P', 'P', 'P', 'P', 'P', 'P'],
            ['R', 'N', 'B', 'Q', 'K', 'B', 'N', 'R']
        ]
        return board

    def draw_board(self):
        """Draws the entire chess board and pieces on the canvas."""
        self.canvas.delete("all")
        for r in range(8):
            for c in range(8):
                # If board is flipped, calculate board coordinates from display coordinates
                board_r = 7 - r if self.board_flipped else r
                board_c = 7 - c if self.board_flipped else c

                x1, y1 = c * self.square_size, r * self.square_size
                x2, y2 = x1 + self.square_size, y1 + self.square_size
                
                color = THEME["light_square"] if (r + c) % 2 == 0 else THEME["dark_square"]
                
                # Highlight selected piece, converting from board to display coordinates
                if self.selected_piece_pos:
                    sel_r, sel_c = self.selected_piece_pos
                    disp_sel_r = 7 - sel_r if self.board_flipped else sel_r
                    disp_sel_c = 7 - sel_c if self.board_flipped else sel_c
                    if (r, c) == (disp_sel_r, disp_sel_c):
                        color = THEME["highlight_color"]

                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")
                
                piece = self.board[board_r][board_c]
                if piece != ' ':
                    piece_color = "#1E2749" if piece.islower() else "#FFFFFF"
                    self.canvas.create_text(x1 + self.square_size / 2, y1 + self.square_size / 2,
                                            text=PIECES[piece], font=THEME["font"], fill=piece_color)
        
        # Draw legal moves, converting from board to display coordinates
        for move_r, move_c in self.legal_moves:
            disp_r = 7 - move_r if self.board_flipped else move_r
            disp_c = 7 - move_c if self.board_flipped else move_c
            x1, y1 = disp_c * self.square_size, disp_r * self.square_size
            self.canvas.create_oval(x1 + 32, y1 + 32, x1 + 48, y1 + 48,
                                    fill=THEME["highlight_color"], outline="")

    def on_square_click(self, event):
        """Handles mouse clicks on the canvas."""
        if self.game_over or self.current_turn != self.player_color:
            return
        
        # Convert display coordinates to board coordinates
        disp_c = event.x // self.square_size
        disp_r = event.y // self.square_size
        
        board_r = 7 - disp_r if self.board_flipped else disp_r
        board_c = 7 - disp_c if self.board_flipped else disp_c

        if (board_r, board_c) in self.legal_moves:
            self.make_move(self.selected_piece_pos, (board_r, board_c))
        else:
            self.handle_piece_selection(board_r, board_c)

    def handle_piece_selection(self, r, c):
        """Handles the logic for selecting or deselecting a piece."""
        if (r, c) == self.selected_piece_pos:
            self.selected_piece_pos = None
            self.legal_moves = []
        else:
            piece = self.board[r][c]
            if piece != ' ' and self.get_piece_color(piece) == self.current_turn:
                self.selected_piece_pos = (r, c)
                self.legal_moves = self.get_legal_moves(r, c)
            else:
                self.selected_piece_pos = None
                self.legal_moves = []
        self.draw_board()

    def make_move(self, start_pos, end_pos):
        """Executes a move, updates the board, and manages game flow."""
        s_r, s_c = start_pos
        e_r, e_c = end_pos
        piece = self.board[s_r][s_c]
        piece_color = self.get_piece_color(piece)
        
        # Add current board state to history
        self.history.append(tuple(map(tuple, self.board)))

        self.board[e_r][e_c] = piece
        self.board[s_r][s_c] = ' '
        if piece.lower() == 'p' and (e_r == 0 or e_r == 7):
            self.board[e_r][e_c] = 'Q' if piece_color == 'white' else 'q'
        self.selected_piece_pos = None
        self.legal_moves = []
        self.current_turn = 'black' if self.current_turn == 'white' else 'white'
        self.draw_board()
        if self.is_game_over():
            self.show_game_over_message()
            return
        if not self.game_over and self.current_turn != self.player_color:
            self.master.update() # Update the UI to show the player's move
            self.after(100, self.computer_move) # Give a brief pause

    def computer_move(self):
        """The computer's AI logic to select and make a move using minimax."""
        best_move = None
        is_maximizing = (self.current_turn == 'white')
        best_score = float('-inf') if is_maximizing else float('inf')
        alpha = float('-inf')
        beta = float('inf')
        
        moves = self.get_all_legal_moves_for_player(self.current_turn)
        random.shuffle(moves) # Add randomness for variety

        for start_pos, end_pos in moves:
            s_r, s_c = start_pos
            e_r, e_c = end_pos
            piece_moved = self.board[s_r][s_c]
            piece_captured = self.board[e_r][e_c]
            
            self.board[e_r][e_c] = piece_moved
            self.board[s_r][s_c] = ' '
            
            score = self.minimax(SEARCH_DEPTH - 1, alpha, beta, not is_maximizing)
            
            self.board[s_r][s_c] = piece_moved
            self.board[e_r][e_c] = piece_captured
            
            if is_maximizing:
                if score > best_score:
                    best_score = score
                    best_move = (start_pos, end_pos)
                alpha = max(alpha, best_score)
            else:
                if score < best_score:
                    best_score = score
                    best_move = (start_pos, end_pos)
                beta = min(beta, best_score)
            
            if beta <= alpha:
                break # Alpha-beta pruning

        if best_move:
            self.make_move(best_move[0], best_move[1])

    def minimax(self, depth, alpha, beta, is_maximizing_player):
        """Minimax algorithm with alpha-beta pruning."""
        if depth == 0 or self.is_game_over(check_turn=False):
            return self.evaluate_board()

        moves = self.get_all_legal_moves_for_player('white' if is_maximizing_player else 'black')

        if is_maximizing_player:
            max_eval = float('-inf')
            for start_pos, end_pos in moves:
                s_r, s_c = start_pos
                e_r, e_c = end_pos
                piece_moved = self.board[s_r][s_c]
                piece_captured = self.board[e_r][e_c]
                self.board[e_r][e_c] = piece_moved
                self.board[s_r][s_c] = ' '
                
                eval = self.minimax(depth - 1, alpha, beta, False)
                
                self.board[s_r][s_c] = piece_moved
                self.board[e_r][e_c] = piece_captured
                
                max_eval = max(max_eval, eval)
                alpha = max(alpha, eval)
                if beta <= alpha:
                    break
            return max_eval
        else: # Minimizing player
            min_eval = float('inf')
            for start_pos, end_pos in moves:
                s_r, s_c = start_pos
                e_r, e_c = end_pos
                piece_moved = self.board[s_r][s_c]
                piece_captured = self.board[e_r][e_c]
                self.board[e_r][e_c] = piece_moved
                self.board[s_r][s_c] = ' '
                
                eval = self.minimax(depth - 1, alpha, beta, True)
                
                self.board[s_r][s_c] = piece_moved
                self.board[e_r][e_c] = piece_captured

                min_eval = min(min_eval, eval)
                beta = min(beta, eval)
                if beta <= alpha:
                    break
            return min_eval

    def evaluate_board(self):
        """
        Calculates the score of the board based on material and position.
        Positive score is good for white, negative is good for black.
        """
        score = 0
        
        # Check for repetition
        board_tuple = tuple(map(tuple, self.board))
        if self.history.count(board_tuple) > 0:
            score -= REPETITION_PENALTY

        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece != ' ':
                    piece_type = piece.lower()
                    piece_color = self.get_piece_color(piece)
                    value = PIECE_VALUES[piece_type]
                    
                    if piece_color == 'white':
                        score += value
                        score += PST[piece_type][r][c]
                    else:
                        score -= value
                        score -= PST[piece_type][7-r][c] # Use mirrored table for black
        return score

    def get_piece_color(self, piece):
        """Determines the color of a piece based on its case."""
        return 'black' if piece.islower() else 'white'

    def find_king(self, color):
        """Finds the position of the specified color's king."""
        king_char = 'k' if color == 'black' else 'K'
        for r in range(8):
            for c in range(8):
                if self.board[r][c] == king_char:
                    return (r, c)
        return None

    def is_square_attacked(self, r, c, attacker_color):
        """Checks if a square is under attack by the opponent."""
        
        # Check for pawn attacks
        pawn_direction = -1 if attacker_color == 'white' else 1
        pawn_char = 'P' if attacker_color == 'white' else 'p'
        for dc in [-1, 1]:
            pr, pc = r + pawn_direction, c + dc
            if self.is_on_board(pr, pc) and self.board[pr][pc] == pawn_char:
                return True

        # Check for knight attacks
        knight_char = 'N' if attacker_color == 'white' else 'n'
        for dr, dc in [(2,1), (2,-1), (-2,1), (-2,-1), (1,2), (1,-2), (-1,2), (-1,-2)]:
            nr, nc = r + dr, c + dc
            if self.is_on_board(nr, nc) and self.board[nr][nc] == knight_char:
                return True
        
        # Check for sliding attacks (Rook, Bishop, Queen)
        sliding_directions = {'r': [(1,0), (-1,0), (0,1), (0,-1)], 'b': [(1,1), (1,-1), (-1,1), (-1,-1)]}
        for piece_type, directions in sliding_directions.items():
            for dr, dc in directions:
                for i in range(1, 8):
                    nr, nc = r + i * dr, c + i * dc
                    if not self.is_on_board(nr, nc): break
                    piece = self.board[nr][nc]
                    if piece != ' ':
                        if self.get_piece_color(piece) == attacker_color:
                            p_type = piece.lower()
                            if p_type == piece_type or p_type == 'q': return True
                        break

        # Check for king attacks
        king_char = 'K' if attacker_color == 'white' else 'k'
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0: continue
                nr, nc = r + dr, c + dc
                if self.is_on_board(nr, nc) and self.board[nr][nc] == king_char:
                    return True
        return False

    def get_legal_moves(self, r, c):
        """Generates all legal moves for a piece, ensuring a move does not leave the king in check."""
        piece = self.board[r][c]
        my_color = self.get_piece_color(piece)
        opponent_color = 'white' if my_color == 'black' else 'black'
        pseudo_legal_moves = self.get_pseudo_legal_moves(r, c)
        legal_moves = []
        for move in pseudo_legal_moves:
            s_r, s_c = r, c
            e_r, e_c = move
            piece_moved = self.board[s_r][s_c]
            piece_captured = self.board[e_r][e_c]
            self.board[e_r][e_c] = piece_moved
            self.board[s_r][s_c] = ' '
            king_pos = self.find_king(my_color)
            if king_pos and not self.is_square_attacked(king_pos[0], king_pos[1], opponent_color):
                legal_moves.append(move)
            self.board[s_r][s_c] = piece_moved
            self.board[e_r][e_c] = piece_captured
        return legal_moves

    def get_pseudo_legal_moves(self, r, c):
        """Gets all possible moves for a piece based on its movement rules, without checking for check."""
        piece = self.board[r][c]
        piece_type = piece.lower()
        if piece_type == 'p': return self.get_pawn_moves(r, c)
        if piece_type == 'r': return self.get_sliding_moves(r, c, [(1,0), (-1,0), (0,1), (0,-1)])
        if piece_type == 'n': return self.get_knight_moves(r, c)
        if piece_type == 'b': return self.get_sliding_moves(r, c, [(1,1), (1,-1), (-1,1), (-1,-1)])
        if piece_type == 'q': return self.get_sliding_moves(r, c, [(1,0), (-1,0), (0,1), (0,-1), (1,1), (1,-1), (-1,1), (-1,-1)])
        if piece_type == 'k': return self.get_king_moves(r, c)
        return []

    def get_all_legal_moves_for_player(self, color):
        """Gathers all legal moves for all pieces of a given color."""
        all_moves = []
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece != ' ' and self.get_piece_color(piece) == color:
                    moves = self.get_legal_moves(r, c)
                    for move in moves:
                        all_moves.append(((r, c), move))
        return all_moves

    def get_pawn_moves(self, r, c):
        moves = []
        color = self.get_piece_color(self.board[r][c])
        direction = -1 if color == 'white' else 1
        if self.is_on_board(r + direction, c) and self.board[r + direction][c] == ' ':
            moves.append((r + direction, c))
            if (color == 'white' and r == 6) or (color == 'black' and r == 1):
                if self.is_on_board(r + 2 * direction, c) and self.board[r + 2 * direction][c] == ' ':
                    moves.append((r + 2 * direction, c))
        for dc in [-1, 1]:
            if self.is_on_board(r + direction, c + dc):
                target = self.board[r + direction][c + dc]
                if target != ' ' and self.get_piece_color(target) != color:
                    moves.append((r + direction, c + dc))
        return moves

    def get_sliding_moves(self, r, c, directions):
        moves = []
        color = self.get_piece_color(self.board[r][c])
        for dr, dc in directions:
            for i in range(1, 8):
                nr, nc = r + i * dr, c + i * dc
                if not self.is_on_board(nr, nc): break
                target = self.board[nr][nc]
                if target == ' ':
                    moves.append((nr, nc))
                elif self.get_piece_color(target) != color:
                    moves.append((nr, nc)); break
                else: break
        return moves

    def get_knight_moves(self, r, c):
        moves = []
        color = self.get_piece_color(self.board[r][c])
        for dr, dc in [(2,1), (2,-1), (-2,1), (-2,-1), (1,2), (1,-2), (-1,2), (-1,-2)]:
            nr, nc = r + dr, c + dc
            if self.is_on_board(nr, nc):
                target = self.board[nr][nc]
                if target == ' ' or self.get_piece_color(target) != color:
                    moves.append((nr, nc))
        return moves

    def get_king_moves(self, r, c):
        moves = []
        color = self.get_piece_color(self.board[r][c])
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0: continue
                nr, nc = r + dr, c + dc
                if self.is_on_board(nr, nc):
                    target = self.board[nr][nc]
                    if target == ' ' or self.get_piece_color(target) != color:
                        moves.append((nr, nc))
        return moves

    def is_on_board(self, r, c):
        """Checks if a given row and column are within the board's boundaries."""
        return 0 <= r < 8 and 0 <= c < 8

    def is_game_over(self, check_turn=True):
        """Checks for checkmate or stalemate."""
        turn = self.current_turn if check_turn else ('white' if self.current_turn == 'black' else 'black')
        if not self.get_all_legal_moves_for_player(turn):
            self.game_over = True
            king_pos = self.find_king(turn)
            opponent_color = 'white' if turn == 'black' else 'black'
            if king_pos and self.is_square_attacked(king_pos[0], king_pos[1], opponent_color):
                self.winner = opponent_color.capitalize()
            else:
                self.winner = 'Stalemate'
            return True
        return False

    def show_game_over_message(self):
        """Displays the final game message (Win/Loss/Stalemate)."""
        if self.winner == 'Stalemate':
            message = "Game Over! Stalemate."
        else:
            message = f"Game Over! {self.winner} wins."
        
        # Create a semi-transparent overlay
        overlay = self.canvas.create_rectangle(0, 0, self.canvas.winfo_width(), self.canvas.winfo_height(),
                                               fill="black", stipple="gray50", outline="")

        # Create a background for the text
        self.canvas.create_rectangle(self.square_size * 1.5, self.square_size * 3.5,
                                     self.square_size * 6.5, self.square_size * 4.5,
                                     fill=THEME["dark_square"], outline="")

        self.canvas.create_text(
            self.canvas.winfo_width() / 2,
            self.canvas.winfo_height() / 2,
            text=message,
            font=("Helvetica", 32, "bold"),
            fill="#FFFFFF"
        )

# --- Main Execution Block ---
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw() # Hide the main window initially
    
    # Show the color selection dialog
    dialog = ColorSelectionDialog(root, "Choose Color")
    player_color = dialog.result

    if player_color:
        root.deiconify() # Show the main window
        game = ChessGame(root, player_color)
        game.pack(fill="both", expand=True)
        root.mainloop()
