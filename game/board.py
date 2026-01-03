import pygame
from .constants import ROWS, COLS, WHITE, BLACK, SQUARE_SIZE, P_PAWN, P_ROOK, P_KNIGHT, P_BISHOP, P_QUEEN, P_KING, TURN_WHITE, TURN_BLACK
from .piece import Piece

class Board:
    def __init__(self):
        self.board = []
        self.turn = TURN_WHITE
        self.create_board()

    def draw(self, win, valid_moves=None, orientation=TURN_WHITE):
        self.draw_squares(win, orientation)
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.board[row][col]
                if piece != 0:
                    self.draw_piece(win, piece, orientation)
        
        if valid_moves:
            for row, col in valid_moves:
                draw_row = row if orientation == TURN_WHITE else ROWS - 1 - row
                draw_col = col if orientation == TURN_WHITE else COLS - 1 - col
                pygame.draw.circle(win, (0, 255, 0), (draw_col * SQUARE_SIZE + SQUARE_SIZE // 2, draw_row * SQUARE_SIZE + SQUARE_SIZE // 2), 15)

    def create_board(self):
        for row in range(ROWS):
            self.board.append([])
            for col in range(COLS):
                if row == 1:
                    self.board[row].append(Piece(row, col, TURN_BLACK, P_PAWN))
                elif row == 6:
                    self.board[row].append(Piece(row, col, TURN_WHITE, P_PAWN))
                elif row == 0:
                    self.board[row].append(self._get_back_row_piece(row, col, TURN_BLACK))
                elif row == 7:
                    self.board[row].append(self._get_back_row_piece(row, col, TURN_WHITE))
                else:
                    self.board[row].append(0)

    def _get_back_row_piece(self, row, col, color):
        if col == 0 or col == 7:
            return Piece(row, col, color, P_ROOK)
        elif col == 1 or col == 6:
            return Piece(row, col, color, P_KNIGHT)
        elif col == 2 or col == 5:
            return Piece(row, col, color, P_BISHOP)
        elif col == 3:
            return Piece(row, col, color, P_QUEEN)
        elif col == 4:
            return Piece(row, col, color, P_KING)
        return 0

    def draw_squares(self, win, orientation):
        win.fill(BLACK)
        for row in range(ROWS):
            for col in range(row % 2, COLS, 2):
                draw_row = row if orientation == TURN_WHITE else ROWS - 1 - row
                # Checkerboard pattern calculation needs care if we flip rows.
                # Standard: (row+col)%2 == 0 is one color.
                # If we flip coordinates, the squares physically stay same color.
                # So we just draw squares at (draw_row, draw_col) or (col, row).
                # Actually draw_squares just draws the grid.
                # The physical screen square at (0,0) is always top-left.
                # If orientation is Black: board[7][7] is at (0,0).
                # A square's color depends on its *logical* coordinate? No, it's a fixed grid.
                # (0,0) is light or dark? usually light (a8).
                # Let's just keep the grid static as it's symmetric!
                # But wait, a1 is dark, a8 is light. (0,0) on screen.
                # If White at bottom: (7, 0) is a1 (Dark).
                # If Black at bottom: (0, 7) is h8 (Dark).
                # So standard checkerboard (row+col)%2 works for both if we assume the grid is fixed.
                pass 
                
        # Actually simpler: Just draw the squares based on screen coords.
        for row in range(ROWS):
            for col in range(COLS):
                 # color based on row+col
                 color = WHITE if (row + col) % 2 == 0 else BLACK
                 pygame.draw.rect(win, color, (col*SQUARE_SIZE, row*SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

    def draw_piece(self, win, piece, orientation):
        draw_row = piece.row if orientation == TURN_WHITE else ROWS - 1 - piece.row
        draw_col = piece.col if orientation == TURN_WHITE else COLS - 1 - piece.col
        
        x = SQUARE_SIZE * draw_col + SQUARE_SIZE // 2
        y = SQUARE_SIZE * draw_row + SQUARE_SIZE // 2
        
        # We need to manually draw the piece because Piece.draw uses self.x/y which are pre-calculated.
        # It's better to update Piece.draw to accept rect or just do it here.
        # Actually Piece class updates self.x/self.y in calc_pos().
        # Let's just calculate render pos here or update piece logic.
        # Updating piece logic is invasive. Let's just render the sprite here using the logic.
        
        radius = SQUARE_SIZE // 2 - 10 # PADDING
        
        # Draw Sprite check
        if piece.color in Piece.SPRITES and piece.type in Piece.SPRITES[piece.color]:
            sprite = Piece.SPRITES[piece.color][piece.type]
            win.blit(sprite, (x - sprite.get_width()//2, y - sprite.get_height()//2))
        else:
            # Fallback
            pygame.draw.circle(win, (128, 128, 128), (x, y), radius + 2)
            pygame.draw.circle(win, piece.color, (x, y), radius)
    def get_piece(self, row, col):
        return self.board[row][col]

    def move(self, piece, row, col):
        valid = self.get_valid_moves(piece)
        if (row, col) not in valid:
            print(f"Move Rejected: {piece.type} to ({row}, {col}). Valid: {valid}")
            return False
        print(f"Move Accepted: {piece.type} to ({row}, {col})")

        # Castling Move Detection
        if piece.type == P_KING and abs(col - piece.col) == 2:
            # Move Rook
            if col == 6: # King Side
                rook = self.board[piece.row][7]
                if rook:
                    self.board[piece.row][7] = 0
                    self.board[piece.row][5] = rook
                    rook.move(piece.row, 5)
            elif col == 2: # Queen Side
                rook = self.board[piece.row][0]
                if rook:
                    self.board[piece.row][0] = 0
                    self.board[piece.row][3] = rook
                    rook.move(piece.row, 3)

        # Basic Move
        self.board[piece.row][piece.col] = 0
        self.board[row][col] = piece
        piece.move(row, col)

        # Promotion
        if row == 0 or row == ROWS - 1:
            if piece.type == P_PAWN:
                piece.type = P_QUEEN
        
        self.change_turn()
        return True

    def get_valid_moves(self, piece):
        moves = {}
        # Get all pseudo-legal moves (geometric)
        candidates = []
        if piece.type == P_PAWN:
            candidates.extend(self._get_pawn_moves(piece))
        elif piece.type == P_ROOK:
            candidates.extend(self._get_sliding_moves(piece, [(0, 1), (0, -1), (1, 0), (-1, 0)]))
        elif piece.type == P_BISHOP:
            candidates.extend(self._get_sliding_moves(piece, [(1, 1), (1, -1), (-1, 1), (-1, -1)]))
        elif piece.type == P_KNIGHT:
            candidates.extend(self._get_knight_moves(piece))
        elif piece.type == P_QUEEN:
            candidates.extend(self._get_sliding_moves(piece, [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]))
        elif piece.type == P_KING:
            candidates.extend(self._get_king_moves(piece))
        
        # Filter for checks
        real_moves = []
        for r, c in candidates:
            if self.simulate_move(piece, r, c):
                real_moves.append((r, c))
        
        return real_moves

    def simulate_move(self, piece, row, col):
        # Save state
        original_row, original_col = piece.row, piece.col
        target_piece = self.board[row][col]
        
        # Move
        self.board[piece.row][piece.col] = 0
        self.board[row][col] = piece
        piece.row = row
        piece.col = col
        
        # Check if legal (king not in check)
        is_valid = not self.is_in_check(piece.color)
        
        # Undo move
        piece.row = original_row
        piece.col = original_col
        self.board[original_row][original_col] = piece
        self.board[row][col] = target_piece
        
        return is_valid

    def is_in_check(self, color):
        # Find King
        king_pos = None
        for r in range(ROWS):
            for c in range(COLS):
                p = self.board[r][c]
                if p != 0 and p.type == P_KING and p.color == color:
                    king_pos = (r, c)
                    break
            if king_pos: break
            
        if not king_pos:
            return False # Should not happen unless king captured (bug)

        opponent_color = TURN_BLACK if color == TURN_WHITE else TURN_WHITE
        return self.is_square_under_attack(king_pos[0], king_pos[1], opponent_color)

    def is_square_under_attack(self, row, col, attacker_color):
        # Check all opponent pieces to see if they can hit (row, col)
        # We can reuse the move generation logic but inverted?
        # Or just iterate all enemy pieces and see if their pseudo-legal moves include (row, col)
        
        for r in range(ROWS):
            for c in range(COLS):
                piece = self.board[r][c]
                if piece != 0 and piece.color == attacker_color:
                    # Get pseudo moves
                    moves = []
                    if piece.type == P_PAWN:
                        # Pawn attacks are specific (diagonals)
                        direction = -1 if piece.color == TURN_WHITE else 1
                        # Attack Left
                        if 0 <= piece.row + direction < ROWS and 0 <= piece.col - 1 < COLS:
                            if piece.row + direction == row and piece.col - 1 == col: return True
                        # Attack Right
                        if 0 <= piece.row + direction < ROWS and 0 <= piece.col + 1 < COLS:
                            if piece.row + direction == row and piece.col + 1 == col: return True
                    else:
                        # For other pieces, generate moves and check
                        # Note: basic move gen includes blocked squares for sliding pieces
                        # checking if 'row, col' is in list is enough
                        if piece.type == P_ROOK:
                            moves = self._get_sliding_moves(piece, [(0, 1), (0, -1), (1, 0), (-1, 0)])
                        elif piece.type == P_BISHOP:
                            moves = self._get_sliding_moves(piece, [(1, 1), (1, -1), (-1, 1), (-1, -1)])
                        elif piece.type == P_KNIGHT:
                            moves = self._get_knight_moves(piece)
                        elif piece.type == P_QUEEN:
                            moves = self._get_sliding_moves(piece, [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)])
                        elif piece.type == P_KING:
                            moves = self._get_king_moves(piece, include_castling=False)
                        
                        if (row, col) in moves:
                            return True
        return False

    def _get_pawn_moves(self, piece):
        moves = []
        direction = -1 if piece.color == TURN_WHITE else 1
        start_row = 6 if piece.color == TURN_WHITE else 1
        
        # Forward 1
        if 0 <= piece.row + direction < ROWS and self.board[piece.row + direction][piece.col] == 0:
            moves.append((piece.row + direction, piece.col))
            # Forward 2
            if piece.row == start_row and self.board[piece.row + 2 * direction][piece.col] == 0:
                moves.append((piece.row + 2 * direction, piece.col))
        
        # Captures
        for dc in [-1, 1]:
            nr, nc = piece.row + direction, piece.col + dc
            if 0 <= nr < ROWS and 0 <= nc < COLS:
                target = self.board[nr][nc]
                if target != 0 and target.color != piece.color:
                    moves.append((nr, nc))
        
        return moves

    def _get_sliding_moves(self, piece, directions):
        moves = []
        for dr, dc in directions:
            for i in range(1, 8):
                nr, nc = piece.row + dr * i, piece.col + dc * i
                if not (0 <= nr < ROWS and 0 <= nc < COLS):
                    break
                target = self.board[nr][nc]
                if target == 0:
                    moves.append((nr, nc))
                elif target.color != piece.color:
                    moves.append((nr, nc))
                    break # Capture and stop
                else:
                    break # Blocked by own piece
        return moves

    def _get_knight_moves(self, piece):
        moves = []
        offsets = [(1, 2), (1, -2), (-1, 2), (-1, -2),
                   (2, 1), (2, -1), (-2, 1), (-2, -1)]
        for dr, dc in offsets:
            nr, nc = piece.row + dr, piece.col + dc
            if 0 <= nr < ROWS and 0 <= nc < COLS:
                target = self.board[nr][nc]
                if target == 0 or target.color != piece.color:
                    moves.append((nr, nc))
        return moves

    def _get_king_moves(self, piece, include_castling=True):
        moves = []
        offsets = [(0, 1), (0, -1), (1, 0), (-1, 0),
                   (1, 1), (1, -1), (-1, 1), (-1, -1)]
        for dr, dc in offsets:
            nr, nc = piece.row + dr, piece.col + dc
            if 0 <= nr < ROWS and 0 <= nc < COLS:
                target = self.board[nr][nc]
                if target == 0 or target.color != piece.color:
                    moves.append((nr, nc))
        
        # Castling
        if include_castling and not piece.has_moved and not self.is_in_check(piece.color):
            # King side (Right)
            r_rook = self.board[piece.row][7]
            if r_rook != 0 and r_rook.type == P_ROOK and not r_rook.has_moved:
                # Check path clear (5, 6)
                if self.board[piece.row][5] == 0 and self.board[piece.row][6] == 0:
                    # Check path not attacked (5 and 6)
                    if not self.is_square_under_attack(piece.row, 5, TURN_BLACK if piece.color == TURN_WHITE else TURN_WHITE) and \
                       not self.is_square_under_attack(piece.row, 6, TURN_BLACK if piece.color == TURN_WHITE else TURN_WHITE):
                        moves.append((piece.row, 6))

            # Queen side (Left)
            l_rook = self.board[piece.row][0]
            if l_rook != 0 and l_rook.type == P_ROOK and not l_rook.has_moved:
                # Check path clear (1, 2, 3)
                if self.board[piece.row][1] == 0 and self.board[piece.row][2] == 0 and self.board[piece.row][3] == 0:
                    if not self.is_square_under_attack(piece.row, 3, TURN_BLACK if piece.color == TURN_WHITE else TURN_WHITE) and \
                       not self.is_square_under_attack(piece.row, 2, TURN_BLACK if piece.color == TURN_WHITE else TURN_WHITE):
                        moves.append((piece.row, 2))

        return moves



    def change_turn(self):
        if self.turn == TURN_WHITE:
            self.turn = TURN_BLACK
        else:
            self.turn = TURN_WHITE

    def get_all_legal_moves(self, color):
        all_moves = []
        for r in range(ROWS):
            for c in range(COLS):
                piece = self.board[r][c]
                if piece != 0 and piece.color == color:
                    valid_moves = self.get_valid_moves(piece)
                    if valid_moves:
                        all_moves.extend(valid_moves)
        return all_moves

    def is_checkmate(self, color):
        if not self.is_in_check(color):
            return False
        return len(self.get_all_legal_moves(color)) == 0

    def is_stalemate(self, color):
        if self.is_in_check(color):
            return False
        return len(self.get_all_legal_moves(color)) == 0
