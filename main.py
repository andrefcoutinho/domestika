import pygame
import sys
from game import Game

def main():
    pygame.init()
    pygame.display.set_caption("Dragon Ball Platformer")
    game = Game()
    game.run()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
