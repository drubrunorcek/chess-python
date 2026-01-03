import pygame
from .constants import SQUARE_SIZE, GREY, P_PAWN, P_ROOK, P_KNIGHT, P_BISHOP, P_QUEEN, P_KING, TURN_WHITE, TURN_BLACK

class Piece:
    def __init__(self, row, col, color, piece_type):
        self.row = row
        self.col = col
        self.color = color
        self.type = piece_type
        self.x = 0
        self.y = 0
        self.has_moved = False
        self.calc_pos()
        
        # Load image (placeholder logic for now, we will add images later)
        self.image = None

    def calc_pos(self):
        self.x = SQUARE_SIZE * self.col + SQUARE_SIZE // 2
        self.y = SQUARE_SIZE * self.row + SQUARE_SIZE // 2

    PADDING = 10
    OUTLINE = 2
    SPRITES = {}

    def draw(self, win):
        if self.SPRITES:
            sprite = self.SPRITES[self.color][self.type]
            # Center the sprite
            # Assuming sprite is already scaled or we scale it here if needed
            # For now assume sprite size is close to SQUARE_SIZE or we blit centered
            
            # If the sprite is too big/small, let's scale it to fit the square with some padding
            scale_size = SQUARE_SIZE - self.PADDING * 2
            if sprite.get_width() != scale_size:
                sprite = pygame.transform.scale(sprite, (scale_size, scale_size))

            win.blit(sprite, (self.x - sprite.get_width() // 2, self.y - sprite.get_height() // 2))
        else:
            # Fallback if no sprites loaded
            radius = SQUARE_SIZE // 2 - self.PADDING
            color = (255, 255, 255) if self.color == 'white' else (0, 0, 0)
            pygame.draw.circle(win, color, (self.x, self.y), radius)

    def move(self, row, col):
        self.row = row
        self.col = col
        self.has_moved = True
        self.calc_pos()
