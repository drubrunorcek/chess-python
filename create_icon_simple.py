
# Fallback: Just draw a simple white pawn shape on a surface and save it
# since installing heavy imaging libraries is failing on Windows due to dll issues.
import pygame

pygame.init()
surf = pygame.Surface((256, 256), pygame.SRCALPHA)

# Draw a pawn-like shape
color = (255, 255, 255)
# Head
pygame.draw.circle(surf, color, (128, 80), 40)
# Body
pygame.draw.polygon(surf, color, [(128, 60), (80, 200), (176, 200)])
# Base
pygame.draw.rect(surf, color, (60, 200, 136, 30))

pygame.image.save(surf, "assets/icon.png")

from PIL import Image
img = Image.open("assets/icon.png")
img.save("assets/icon.ico")
print("Simple icon created.")

pygame.quit()
