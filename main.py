import pygame
from game.constants import WIDTH, HEIGHT, SQUARE_SIZE, ROWS, COLS
from game.board import Board

FPS = 60
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Python Chess')

import os
from game.piece import Piece
from game.constants import TURN_WHITE, TURN_BLACK

import sys

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

def load_assets():
    pieces = ['pawn', 'rook', 'knight', 'bishop', 'queen', 'king']
    Piece.SPRITES = {TURN_WHITE: {}, TURN_BLACK: {}}
    
    for piece_name in pieces:
        # Load White Piece
        path_w = resource_path(os.path.join('assets', f'w_{piece_name}.svg'))
        if os.path.exists(path_w):
            img = pygame.image.load(path_w).convert_alpha()
            Piece.SPRITES[TURN_WHITE][piece_name] = img
        else:
            print(f"Warning: Could not find {path_w}")
            
        # Load Black Piece
        path_b = resource_path(os.path.join('assets', f'b_{piece_name}.svg'))
        if os.path.exists(path_b):
            img = pygame.image.load(path_b).convert_alpha()
            Piece.SPRITES[TURN_BLACK][piece_name] = img
        else:
            print(f"Warning: Could not find {path_b}")

    # Load Gear
    gear_path = resource_path(os.path.join('assets', 'gear.svg'))
    if os.path.exists(gear_path):
        # Scale gear to be small, e.g., 30x30
        gear_img = pygame.image.load(gear_path).convert_alpha()
        return pygame.transform.scale(gear_img, (30, 30))
    return None

def get_row_col_from_mouse(pos, orientation):
    x, y = pos
    row = y // SQUARE_SIZE
    col = x // SQUARE_SIZE
    
    if orientation == TURN_BLACK:
        row = ROWS - 1 - row
        col = COLS - 1 - col
        
    return row, col

def draw_settings_menu(win):
    # Small dropdown like menu below the gear
    menu_rect = pygame.Rect(WIDTH - 160, 50, 150, 60)
    pygame.draw.rect(win, (50, 50, 50), menu_rect)
    pygame.draw.rect(win, (200, 200, 200), menu_rect, 2)
    
    font = pygame.font.SysFont('comicsans', 20)
    text = font.render("Switch Sides", 1, (255, 255, 255))
    win.blit(text, (WIDTH - 150, 70))
    
    return menu_rect

def draw_game_over(win, text):
    # Overlay
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(200)
    overlay.fill((0, 0, 0))
    win.blit(overlay, (0, 0))

    # Text
    font = pygame.font.SysFont('comicsans', 60)
    render_text = font.render(text, 1, (255, 255, 255))
    win.blit(render_text, (WIDTH/2 - render_text.get_width()/2, HEIGHT/2 - 100))

    # Buttons
    mouse_pos = pygame.mouse.get_pos()
    
    # Play Again Button
    play_again_rect = pygame.Rect(WIDTH/2 - 100, HEIGHT/2, 200, 50)
    color = (0, 255, 0) if play_again_rect.collidepoint(mouse_pos) else (0, 200, 0)
    pygame.draw.rect(win, color, play_again_rect)
    pygame.draw.rect(win, (255, 255, 255), play_again_rect, 2)
    
    font_btn = pygame.font.SysFont('comicsans', 30)
    text_again = font_btn.render("Play Again", 1, (255, 255, 255))
    win.blit(text_again, (WIDTH/2 - text_again.get_width()/2, HEIGHT/2 + 10))

    # Quit Button
    quit_rect = pygame.Rect(WIDTH/2 - 100, HEIGHT/2 + 70, 200, 50)
    color_quit = (255, 0, 0) if quit_rect.collidepoint(mouse_pos) else (200, 0, 0)
    pygame.draw.rect(win, color_quit, quit_rect)
    pygame.draw.rect(win, (255, 255, 255), quit_rect, 2)
    
    text_quit = font_btn.render("Quit", 1, (255, 255, 255))
    win.blit(text_quit, (WIDTH/2 - text_quit.get_width()/2, HEIGHT/2 + 80))

    return play_again_rect, quit_rect

def main():
    run = True
    clock = pygame.time.Clock()
    
    gear_icon = load_assets()
    
    board = Board()
    
    valid_moves = []
    selected_piece = None
    
    game_over = False
    game_over_text = ""
    
    board_orientation = TURN_WHITE
    settings_open = False

    while run:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_e and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                    game_over = True
                    game_over_text = "Debug: Force End"

            if game_over:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    pos = pygame.mouse.get_pos()
                    play_again_rect = pygame.Rect(WIDTH/2 - 100, HEIGHT/2, 200, 50)
                    quit_rect = pygame.Rect(WIDTH/2 - 100, HEIGHT/2 + 70, 200, 50)
                    
                    if play_again_rect.collidepoint(pos):
                        board = Board()
                        selected_piece = None
                        valid_moves = []
                        game_over = False
                        game_over_text = ""
                    elif quit_rect.collidepoint(pos):
                        run = False
            else:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    pos = pygame.mouse.get_pos()
                    x, y = pos
                    
                    # Check Settings Icon Click
                    # Icon pos: WIDTH - 40, 10 (size 30x30)
                    gear_rect = pygame.Rect(WIDTH - 40, 10, 30, 30)
                    if gear_rect.collidepoint(pos):
                        settings_open = not settings_open
                        continue

                    if settings_open:
                        menu_rect = pygame.Rect(WIDTH - 160, 50, 150, 60)
                        if menu_rect.collidepoint(pos):
                            # Clicked Logic "Switch Sides"
                            board_orientation = TURN_BLACK if board_orientation == TURN_WHITE else TURN_WHITE
                            settings_open = False # Close menu after selection
                            continue
                        else:
                            # Click outside closes menu
                            settings_open = False

                    # Board Click
                    # Verify click is within board (if we had UI outside, but here board fills screen mostly)
                    if y < ROWS * SQUARE_SIZE:
                        row, col = get_row_col_from_mouse(pos, board_orientation)
                        clicked_piece = board.get_piece(row, col)

                        if selected_piece:
                            # Move logic
                            if selected_piece.color == board.turn:
                                if board.move(selected_piece, row, col):
                                    # Move successful
                                    selected_piece = None
                                    valid_moves = []
                                else:
                                    if clicked_piece != 0 and clicked_piece.color == board.turn:
                                        selected_piece = clicked_piece
                                        valid_moves = board.get_valid_moves(selected_piece)
                                    else:
                                        selected_piece = None
                                        valid_moves = []
                            else:
                                if clicked_piece != 0 and clicked_piece.color == board.turn:
                                    selected_piece = clicked_piece
                                    valid_moves = board.get_valid_moves(selected_piece)
                                else:
                                    selected_piece = None
                                    valid_moves = []
                        
                        elif clicked_piece != 0 and clicked_piece.color == board.turn:
                            selected_piece = clicked_piece
                            valid_moves = board.get_valid_moves(selected_piece)

        # Draw Game
        board.draw(WIN, valid_moves, board_orientation)
        
        # Draw Gear Icon
        if gear_icon:
            WIN.blit(gear_icon, (WIDTH - 40, 10))
            
        if settings_open:
            draw_settings_menu(WIN)
        
        # Check Game Over Conditions
        if not game_over:
            if board.is_checkmate(board.turn):
                game_over = True
                winner = "White" if board.turn == TURN_BLACK else "Black"
                game_over_text = f"{winner} Wins!"
            elif board.is_stalemate(board.turn):
                game_over = True
                game_over_text = "Draw (Stalemate)!"

        # Draw Game Over Screen
        if game_over:
            draw_game_over(WIN, game_over_text)

        pygame.display.update()

    pygame.quit()

if __name__ == "__main__":
    pygame.font.init()
    main()
