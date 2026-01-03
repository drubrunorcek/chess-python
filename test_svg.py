import pygame
import os

pygame.init()
try:
    white = (255, 255, 255)
    win = pygame.display.set_mode((200, 200))
    win.fill(white)
    
    path = os.path.join('assets', 'test_pawn.svg')
    if os.path.exists(path):
        # Pygame 2+ should handle SVG
        img = pygame.image.load(path)
        win.blit(img, (50, 50))
        pygame.display.flip()
        
        print("SVG Loaded Successfully")
    else:
        print("File not found")
        
except Exception as e:
    print(f"SVG Load Failed: {e}")

pygame.quit()
