import pygame

# Screen dimensions
WIDTH = 800
HEIGHT = 800
ROWS = 8
COLS = 8
SQUARE_SIZE = WIDTH // COLS

# Colors
WHITE = (235, 235, 208)
BLACK = (119, 148, 85) # Greenish for dark squares
GREY = (128, 128, 128)
YELLOW = (255, 255, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)

# Pieces
P_PAWN = 'pawn'
P_ROOK = 'rook'
P_KNIGHT = 'knight'
P_BISHOP = 'bishop'
P_QUEEN = 'queen'
P_KING = 'king'

# Sides
TURN_WHITE = 'white'
TURN_BLACK = 'black'
