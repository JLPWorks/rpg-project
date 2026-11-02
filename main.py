import sys
import platform
import ctypes
import pygame
from src.game import Game

def main():
    if platform.system() == "Windows":
        ctypes.windll.user32.SetProcessDPIAware()
        
    game = Game()
    game.run()
    pygame.quit()
    sys.exit()
    
if __name__ == "__main__":
    main()