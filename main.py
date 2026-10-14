"""IMPORTS"""

import copy  # self-explanatory
import json  # for saving settings (and other stuff)
import math  # also self-explanatory
import os  # for odd tasks
import pickle  # for saving the dictionary with tuples as keys
import random  # self-explanatory

import numpy as np  # for easier array manipulation
from tqdm import tqdm  # for loading screens

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = (
    "hide"  # turn off the pygame welcome screen (It's annoying)
)
import sys  # for system handling
import time  # for faking a loading process when the AI makes a turn

import pygame  # for graphics
from tensorflow import keras  # for CNN

"""
Each function that I consider as crucial is marked with a number.
This number signifies the number of hours I haven't slept to either make it work or optimize it
to the current state (including past versions that aren't included in the final project).
"""


##########################
### Game Graphics ###
##########################
class Graphics:
    """
    The graphical part of the game. This class determines the way the game looks and how
    the player interacts with it.
    """

    def __init__(self):
        # Initiate pygame (required for other imported components to function)
        pygame.init()

        # Get information about the machine to adjust the rendering scale
        self.info = pygame.display.Info()

        # Set the width and height according to the display info
        self.WIDTH, self.HEIGHT = int(self.info.current_w), int(self.info.current_h)

        # Create the main screen for the game, remove the border, scale it to for the screen,
        # use double-buf for smoother rendering
        self.screen = pygame.display.set_mode(
            (self.WIDTH, self.HEIGHT), pygame.SCALED | pygame.DOUBLEBUF
        )

        # Define the coloring scheme
        self.COLOR = {
            "white": (255, 255, 255, 255),
            "black": (0, 0, 0, 0),
            "red": (232, 5, 43, 255),
            "green": (3, 105, 53, 255),
            "blue": (0, 44, 131, 255),
            "yellow": (255, 222, 0, 255),
        }

        self.load_settings()

    def load_settings(self):  # 2
        """Load the settings from a "settings" file. If no such file exists set them to default."""
        default_settings = {
            # Visual settings
            "BACKGROUND_COLOR": self.COLOR["red"],
            "TITLE_COLOR": self.COLOR["black"],
            "TURN_DECLARATION_COLOR1": self.COLOR["black"],
            "TURN_DECLARATION_COLOR2": self.Util.brightness_adjustment(
                self.COLOR["red"], 0.5
            ),
            "BUTTON_RECT_COLOR": self.COLOR["black"],
            "BUTTON_TEXT_COLOR": self.COLOR["red"],
            "ADJ_RECT_COLOR": self.COLOR["white"],
            "ADJ_TEXT_COLOR": self.COLOR["black"],
            "GAME_BOARD_COLOR": self.COLOR["black"],
            "SPECIAL_SPOTS_COLOR": self.COLOR["white"],
            "TEXT_FONT": "EASPORTS15.ttf",
            # Technical settings
            "DIFFICULTY": [[0, 0], [0, 0]],
            "PLAYER_NAMES": ["Player 1", "Player 2"],
        }

        try:
            with open("settings", "r") as f:
                settings = json.load(f)
        except (OSError, json.JSONDecodeError):
            settings = default_settings

        # Apply the settings
        for key, value in settings.items():
            setattr(self, key, value)

    def save_settings(self):
        current_settings = {
            "BACKGROUND_COLOR": self.BACKGROUND_COLOR,
            "TITLE_COLOR": self.TITLE_COLOR,
            "TURN_DECLARATION_COLOR1": self.TURN_DECLARATION_COLOR1,
            "TURN_DECLARATION_COLOR2": self.TURN_DECLARATION_COLOR2,
            "BUTTON_RECT_COLOR": self.BUTTON_RECT_COLOR,
            "BUTTON_TEXT_COLOR": self.BUTTON_TEXT_COLOR,
            "ADJ_RECT_COLOR": self.ADJ_RECT_COLOR,
            "ADJ_TEXT_COLOR": self.ADJ_TEXT_COLOR,
            "GAME_BOARD_COLOR": self.GAME_BOARD_COLOR,
            "SPECIAL_SPOTS_COLOR": self.SPECIAL_SPOTS_COLOR,
            "TEXT_FONT": self.TEXT_FONT,
            "DIFFICULTY": self.DIFFICULTY,
            "PLAYER_NAMES": self.PLAYER_NAMES,
        }

        with open("settings", "w") as f:
            json.dump(current_settings, f, indent=4)

    def run(self):  # 12
        """Run the game."""

        def settings_screen():  # 5
            """The main screen for changing settings inside the game."""

            def theme_selection_sub_screen():  # 1
                """The screen where you select the color pallet for the game."""
                ### SET VARIABLES ###
                THEME1 = {
                    # Visual settings
                    "BACKGROUND_COLOR": self.COLOR["green"],
                    "TITLE_COLOR": self.COLOR["white"],
                    "TURN_DECLARATION_COLOR1": self.COLOR["white"],
                    "TURN_DECLARATION_COLOR2": self.Util.brightness_adjustment(
                        self.COLOR["green"], -0.2
                    ),
                    "BUTTON_RECT_COLOR": self.COLOR["white"],
                    "BUTTON_TEXT_COLOR": self.COLOR["green"],
                    "ADJ_RECT_COLOR": self.Util.brightness_adjustment(
                        self.COLOR["white"], -0.2
                    ),
                    "ADJ_TEXT_COLOR": self.Util.brightness_adjustment(
                        self.COLOR["green"], 0.2
                    ),
                    "GAME_BOARD_COLOR": self.COLOR["white"],
                    "SPECIAL_SPOTS_COLOR": self.Util.brightness_adjustment(
                        self.COLOR["white"], -0.5
                    ),
                }

                THEME2 = {
                    # Visual settings
                    "BACKGROUND_COLOR": self.COLOR["red"],
                    "TITLE_COLOR": self.COLOR["black"],
                    "TURN_DECLARATION_COLOR1": self.COLOR["black"],
                    "TURN_DECLARATION_COLOR2": self.Util.brightness_adjustment(
                        self.COLOR["red"], -0.1
                    ),
                    "BUTTON_RECT_COLOR": self.COLOR["black"],
                    "BUTTON_TEXT_COLOR": self.COLOR["red"],
                    "ADJ_RECT_COLOR": self.COLOR["white"],
                    "ADJ_TEXT_COLOR": self.COLOR["black"],
                    "GAME_BOARD_COLOR": self.COLOR["black"],
                    "SPECIAL_SPOTS_COLOR": self.COLOR["white"],
                }

                THEME3 = {
                    # Visual settings
                    "BACKGROUND_COLOR": self.COLOR["black"],
                    "TITLE_COLOR": self.COLOR["yellow"],
                    "TURN_DECLARATION_COLOR1": self.COLOR["yellow"],
                    "TURN_DECLARATION_COLOR2": self.Util.brightness_adjustment(
                        self.COLOR["yellow"], 0.3
                    ),
                    "BUTTON_RECT_COLOR": self.COLOR["yellow"],
                    "BUTTON_TEXT_COLOR": self.COLOR["black"],
                    "ADJ_RECT_COLOR": self.Util.brightness_adjustment(
                        self.COLOR["yellow"], 0.5
                    ),
                    "ADJ_TEXT_COLOR": self.COLOR["white"],
                    "GAME_BOARD_COLOR": self.COLOR["yellow"],
                    "SPECIAL_SPOTS_COLOR": self.COLOR["white"],
                }

                theme1_button = Graphics.Button(
                    self.screen,
                    "Maccabi",
                    self.WIDTH // 3 // 2,
                    self.HEIGHT // 2,
                    self.WIDTH // 3,
                    self.HEIGHT // 6,
                    THEME1["BUTTON_RECT_COLOR"],
                    THEME1["BUTTON_TEXT_COLOR"],
                    self.TEXT_FONT,
                    self.HEIGHT // 10,
                    border_radius=1,
                    ADJ_RECT_COLOR=THEME1["ADJ_RECT_COLOR"],
                    ADJ_TEXT_COLOR=THEME1["ADJ_TEXT_COLOR"],
                )

                theme2_button = Graphics.Button(
                    self.screen,
                    "Hapoel",
                    self.WIDTH // 2,
                    self.HEIGHT // 2,
                    self.WIDTH // 3,
                    self.HEIGHT // 6,
                    THEME2["BUTTON_RECT_COLOR"],
                    THEME2["BUTTON_TEXT_COLOR"],
                    self.TEXT_FONT,
                    self.HEIGHT // 10,
                    border_radius=1,
                    ADJ_RECT_COLOR=self.COLOR["blue"],
                    ADJ_TEXT_COLOR=self.Util.brightness_adjustment(
                        self.COLOR["red"], -0.3
                    ),
                )

                theme3_button = Graphics.Button(
                    self.screen,
                    "Beitar",
                    self.WIDTH - (self.WIDTH // 3 // 2),
                    self.HEIGHT // 2,
                    self.WIDTH // 3,
                    self.HEIGHT // 6,
                    THEME3["BUTTON_RECT_COLOR"],
                    THEME3["BUTTON_TEXT_COLOR"],
                    self.TEXT_FONT,
                    self.HEIGHT // 10,
                    border_radius=1,
                    ADJ_RECT_COLOR=THEME3["BUTTON_RECT_COLOR"],
                    ADJ_TEXT_COLOR=THEME3["ADJ_TEXT_COLOR"],
                )

                ### RUNTIME ###
                running = True
                while running:
                    # Render background
                    self.screen.fill((0, 0, 0))

                    # Get mouse position
                    mouse_pos = pygame.mouse.get_pos()

                    theme1_button.render(mouse_pos)
                    theme2_button.render(mouse_pos)
                    theme3_button.render(mouse_pos)

                    # finalize rendering
                    pygame.display.flip()

                    ### EVENT HANDLING ###
                    for event in pygame.event.get():
                        # Exiting game
                        if event.type == pygame.QUIT:
                            pygame.quit()
                            sys.exit()

                        # Button press
                        elif event.type == pygame.MOUSEBUTTONDOWN:
                            # Theme 1 was pressed -> apply the theme
                            if theme1_button.button_rect.collidepoint(event.pos):
                                for key, value in THEME1.items():
                                    setattr(self, key, value)
                                running = False

                            # Theme 2 was pressed -> apply the theme
                            elif theme2_button.button_rect.collidepoint(event.pos):
                                for key, value in THEME2.items():
                                    setattr(self, key, value)
                                running = False

                            # Theme 3 was pressed -> apply the theme
                            elif theme3_button.button_rect.collidepoint(event.pos):
                                for key, value in THEME3.items():
                                    setattr(self, key, value)
                                running = False

                        # Keyboard press
                        elif event.type == pygame.KEYDOWN:
                            # ESC pressed -> exit current window
                            if event.key == pygame.K_ESCAPE:
                                running = False

            def name_selection_sub_screen():  # 0.5
                """The screen where you change the names of the players."""

                def input_popup(NAME):  # 0
                    """A popup where you can insert the new name."""
                    ### SET VARIABLES ###
                    pygame.key.set_repeat(
                        300, 30
                    )  # Enable key repeat for smooth typing
                    input_text = NAME

                    input_title = Graphics.Title(
                        self.screen,
                        "Insert Name",
                        self.TITLE_COLOR,
                        self.WIDTH // 2,
                        self.HEIGHT // 5,
                        self.TEXT_FONT,
                        self.HEIGHT // 6,
                    )

                    ### RUNTIME ###
                    active = True
                    while active:
                        ### SET VARIABLES (LIVE) ###
                        text_surface = Graphics.Title(
                            self.screen,
                            input_text,
                            self.TITLE_COLOR,
                            self.WIDTH // 2,
                            self.HEIGHT // 2,
                            self.TEXT_FONT,
                            self.HEIGHT // 12,
                        )

                        # Render background
                        self.screen.fill(self.BACKGROUND_COLOR)

                        ### EVENT HANDLING ###
                        for event in pygame.event.get():
                            # Exit game
                            if event.type == pygame.QUIT:
                                pygame.quit()
                                sys.exit()

                            # Keyboard press
                            elif event.type == pygame.KEYDOWN:
                                # Enter pressed -> return the value
                                if event.key == pygame.K_RETURN:
                                    active = False

                                # Backspace pressed -> delete the last character in the input
                                elif event.key == pygame.K_BACKSPACE:
                                    input_text = input_text[:-1]

                                # Other pressed -> add to the text
                                else:
                                    input_text += event.unicode  # Add character to text

                        # Render title
                        input_title.render()
                        text_surface.render()

                        pygame.display.flip()

                    return input_text

                ### RUNTIME ###
                running = True
                while running:
                    ### SET VARIABLES (LIVE) ###
                    Player1_name = Graphics.Button(
                        self.screen,
                        self.PLAYER_NAMES[0],
                        self.WIDTH // 2,
                        self.HEIGHT // 4 * 3,
                        self.WIDTH // 2,
                        self.HEIGHT // 10,
                        self.TITLE_COLOR,
                        self.BACKGROUND_COLOR,
                        self.TEXT_FONT,
                        self.HEIGHT // 10,
                        border_radius=-1,
                        ADJ_RECT_COLOR=self.BACKGROUND_COLOR,
                        ADJ_TEXT_COLOR=self.TITLE_COLOR,
                    )

                    Player2_name = Graphics.Button(
                        self.screen,
                        self.PLAYER_NAMES[1],
                        self.WIDTH // 2,
                        self.HEIGHT // 4,
                        self.WIDTH // 2,
                        self.HEIGHT // 10,
                        self.TITLE_COLOR,
                        self.BACKGROUND_COLOR,
                        self.TEXT_FONT,
                        self.HEIGHT // 10,
                        border_radius=-1,
                        ADJ_RECT_COLOR=self.BACKGROUND_COLOR,
                        ADJ_TEXT_COLOR=self.TITLE_COLOR,
                    )

                    # Render background
                    self.screen.fill(self.BACKGROUND_COLOR)

                    # Get mouse position
                    mouse_pos = pygame.mouse.get_pos()

                    # Render buttons
                    Player1_name.render(mouse_pos)
                    Player2_name.render(mouse_pos)

                    # Update screen
                    pygame.display.flip()

                    ### EVENT HANDLING ###
                    for event in pygame.event.get():
                        # Exiting game
                        if event.type == pygame.QUIT:
                            pygame.quit()
                            sys.exit()

                        # Button press
                        elif event.type == pygame.MOUSEBUTTONDOWN:
                            # Player1 was pressed -> change his name
                            if Player1_name.button_rect.collidepoint(event.pos):
                                self.PLAYER_NAMES[0] = input_popup(self.PLAYER_NAMES[0])

                            # Player2 was pressed -> change his name
                            elif Player2_name.button_rect.collidepoint(event.pos):
                                self.PLAYER_NAMES[1] = input_popup(self.PLAYER_NAMES[1])

                        # Keyboard press
                        elif event.type == pygame.KEYDOWN:
                            # ESC pressed -> exit current window
                            if event.key == pygame.K_ESCAPE:
                                running = False

            def difficulty_selection_sub_screen():  # 1
                """The screen where you select the difficulty settings."""
                ### SET VARIABLES ###
                # Difficulty positions
                positions = [
                    (self.WIDTH // 4, self.HEIGHT // 3 + self.HEIGHT // 6),
                    (self.WIDTH // 4 * 3, self.HEIGHT // 3 + self.HEIGHT // 6),
                ]
                # Difficulty labels
                difficulty_labels = ["Manual", "Random", "Dictionary", "CNN"]
                difficulty_buttons = []
                for i in range(2):
                    difficulty_buttons.append(
                        Graphics.Switch(
                            self.screen,
                            difficulty_labels,
                            positions[i][0],
                            positions[i][1],
                            self.WIDTH // 5,
                            self.HEIGHT // 11,
                            self.BUTTON_RECT_COLOR,
                            self.BUTTON_TEXT_COLOR,
                            self.TEXT_FONT,
                            self.HEIGHT // 16,
                            border_radius=20,
                            current=self.DIFFICULTY[i][0],
                        )
                    )

                # Buff positions
                positions = [
                    (self.WIDTH // 4, self.HEIGHT // 3 + self.HEIGHT // 6 * 2),
                    (self.WIDTH // 4 * 3, self.HEIGHT // 3 + self.HEIGHT // 6 * 2),
                ]
                # Buff labels
                buff_labels = ["None", "Auto Win"]
                buff_buttons = []
                for i in range(2):
                    buff_buttons.append(
                        Graphics.Switch(
                            self.screen,
                            buff_labels,
                            positions[i][0],
                            positions[i][1],
                            self.WIDTH // 5,
                            self.HEIGHT // 11,
                            self.BUTTON_RECT_COLOR,
                            self.BUTTON_TEXT_COLOR,
                            self.TEXT_FONT,
                            self.HEIGHT // 16,
                            border_radius=20,
                            active=self.DIFFICULTY[i][0] != 0,
                            current=self.DIFFICULTY[i][1],
                        )
                    )

                difficulty_title = Graphics.Title(
                    self.screen,
                    "Difficulty settings",
                    self.TITLE_COLOR,
                    self.WIDTH // 2,
                    self.HEIGHT // 8,
                    self.TEXT_FONT,
                    self.HEIGHT // 6,
                )

                P1_subtitle = Graphics.Title(
                    self.screen,
                    self.PLAYER_NAMES[0],
                    self.TITLE_COLOR,
                    self.WIDTH // 4,
                    self.HEIGHT // 3,
                    self.TEXT_FONT,
                    self.HEIGHT // 11,
                )

                P2_subtitle = Graphics.Title(
                    self.screen,
                    self.PLAYER_NAMES[1],
                    self.TITLE_COLOR,
                    self.WIDTH // 4 * 3,
                    self.HEIGHT // 3,
                    self.TEXT_FONT,
                    self.HEIGHT // 11,
                )

                brain_selection_subtitle = Graphics.Title(
                    self.screen,
                    "Brain Type",
                    self.TITLE_COLOR,
                    self.WIDTH // 2,
                    self.HEIGHT // 3 + self.HEIGHT // 6,
                    self.TEXT_FONT,
                    self.HEIGHT // 11,
                )

                buff_selection_subtitle = Graphics.Title(
                    self.screen,
                    "Buffs",
                    self.TITLE_COLOR,
                    self.WIDTH // 2,
                    self.HEIGHT // 3 + self.HEIGHT // 6 * 2,
                    self.TEXT_FONT,
                    self.HEIGHT // 11,
                )

                ### RUNTIME ###
                running = True
                while running:
                    ### RENDER ###
                    # Render background
                    self.screen.fill(self.BACKGROUND_COLOR)

                    # Get mouse position
                    mouse_pos = pygame.mouse.get_pos()

                    # Render titles
                    difficulty_title.render()
                    P1_subtitle.render()
                    P2_subtitle.render()

                    brain_selection_subtitle.render()
                    if self.DIFFICULTY[0][0] != 0 or self.DIFFICULTY[1][0] != 0:
                        buff_selection_subtitle.render()

                    # Render buttons
                    for i in range(2):
                        difficulty_buttons[i].render(mouse_pos)
                        buff_buttons[i].render(mouse_pos)

                    # Update screen
                    pygame.display.flip()

                    ### EVENT HANDLING ###
                    for event in pygame.event.get():
                        # Exiting game
                        if event.type == pygame.QUIT:
                            pygame.quit()
                            sys.exit()

                        # Button press
                        elif event.type == pygame.MOUSEBUTTONDOWN:
                            for i in range(2):
                                # Difficulty was pressed -> update settings accordingly
                                if difficulty_buttons[i].MODE.button_rect.collidepoint(
                                    event.pos
                                ):
                                    difficulty_buttons[i].switch()
                                    self.DIFFICULTY[i][0] = difficulty_buttons[
                                        i
                                    ].current
                                    buff_buttons[i].toggle(
                                        difficulty_buttons[i].current != 0
                                    )

                                # Buff was pressed -> update settings accordingly if it's active
                                elif buff_buttons[i].active and buff_buttons[
                                    i
                                ].MODE.button_rect.collidepoint(event.pos):
                                    buff_buttons[i].switch()
                                    self.DIFFICULTY[i][1] = buff_buttons[i].current

                        # Keyboard press
                        elif event.type == pygame.KEYDOWN:
                            # ESC pressed -> exit current window
                            if event.key == pygame.K_ESCAPE:
                                running = False

            ### RUNTIME ###
            running = True
            while running:
                ### SET VARIABLES (LIVE) ###
                settings_title = Graphics.Title(
                    self.screen,
                    "Settings",
                    self.TITLE_COLOR,
                    self.WIDTH // 2,
                    self.HEIGHT // 5,
                    self.TEXT_FONT,
                    self.HEIGHT // 6,
                )

                theme_select_button = Graphics.Button(
                    self.screen,
                    "Theme",
                    self.WIDTH // 2,
                    self.HEIGHT // 5 * 3 - self.HEIGHT // 7,
                    self.WIDTH // 3,
                    self.HEIGHT // 10,
                    self.BUTTON_RECT_COLOR,
                    self.BUTTON_TEXT_COLOR,
                    self.TEXT_FONT,
                    self.HEIGHT // 11,
                    border_radius=10,
                    ADJ_RECT_COLOR=self.ADJ_RECT_COLOR,
                    ADJ_TEXT_COLOR=self.ADJ_TEXT_COLOR,
                )

                name_button = Graphics.Button(
                    self.screen,
                    "Names",
                    self.WIDTH // 2,
                    self.HEIGHT // 5 * 3,
                    self.WIDTH // 3,
                    self.HEIGHT // 10,
                    self.BUTTON_RECT_COLOR,
                    self.BUTTON_TEXT_COLOR,
                    self.TEXT_FONT,
                    self.HEIGHT // 11,
                    border_radius=10,
                    ADJ_RECT_COLOR=self.ADJ_RECT_COLOR,
                    ADJ_TEXT_COLOR=self.ADJ_TEXT_COLOR,
                )

                difficulty_select_button = Graphics.Button(
                    self.screen,
                    "Difficulty",
                    self.WIDTH // 2,
                    self.HEIGHT // 5 * 3 + self.HEIGHT // 7,
                    self.WIDTH // 3,
                    self.HEIGHT // 10,
                    self.BUTTON_RECT_COLOR,
                    self.BUTTON_TEXT_COLOR,
                    self.TEXT_FONT,
                    self.HEIGHT // 11,
                    border_radius=10,
                    ADJ_RECT_COLOR=self.ADJ_RECT_COLOR,
                    ADJ_TEXT_COLOR=self.ADJ_TEXT_COLOR,
                )

                # Render background
                self.screen.fill(self.BACKGROUND_COLOR)

                # Get mouse position
                mouse_pos = pygame.mouse.get_pos()

                # Render title
                settings_title.render()

                # Render buttons
                theme_select_button.render(mouse_pos)
                name_button.render(mouse_pos)
                difficulty_select_button.render(mouse_pos)

                # Update screen
                pygame.display.flip()

                ### EVENT HANDLING ###
                for event in pygame.event.get():
                    # Exiting game
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()

                    # Button press
                    elif event.type == pygame.MOUSEBUTTONDOWN:
                        # Theme was pressed -> open theme selection subscreen
                        if theme_select_button.button_rect.collidepoint(event.pos):
                            theme_selection_sub_screen()

                        # Names was pressed -> open name selection subscreen
                        elif name_button.button_rect.collidepoint(event.pos):
                            name_selection_sub_screen()

                        # Difficulty was pressed -> open difficulty selection sub-screen
                        elif difficulty_select_button.button_rect.collidepoint(
                            event.pos
                        ):
                            difficulty_selection_sub_screen()

                    # Keyboard press
                    elif event.type == pygame.KEYDOWN:
                        # ESC pressed -> exit current window
                        if event.key == pygame.K_ESCAPE:
                            running = False

        def game_screen():  # 5
            """The screen where the game is running."""

            def tutorial_popup():
                image = pygame.image.load("Tutorial page.png")
                image = pygame.transform.scale(
                    image, (self.WIDTH // 2, self.HEIGHT // 2)
                )

                text1 = Graphics.Title(
                    self.screen,
                    "On the right we got the score\non the left we got the names\nThe highlighted player must go\nYou are at the gray spot in the middle\nTo go, choose an adjacent point\nYou can't go on the same line twice\nYou get an extra turn if you have been here before",
                    (255, 255, 255),
                    self.WIDTH // 2,
                    self.HEIGHT // 16 * 13,
                    self.TEXT_FONT,
                    30,
                )

                ### RUNTIME ###
                running = True
                while running:
                    ### RENDER ###
                    # Render background
                    self.screen.fill(self.BACKGROUND_COLOR)

                    # render image
                    self.screen.blit(image, (self.WIDTH // 4, self.HEIGHT // 4))

                    # render text
                    text1.render(True)

                    pygame.display.flip()

                    ### EVENT HANDLING ###
                    for event in pygame.event.get():
                        # Keyboard press or Button press
                        if (
                            event.type == pygame.KEYDOWN
                            or event.type == pygame.MOUSEBUTTONDOWN
                        ):
                            running = False

            def declaration_popup():  # 0
                """The screen that declares the winner."""
                ### SET VARIABLES ###
                if game_state == 1:
                    declaration1 = Graphics.Title(
                        self.screen,
                        "Congratulations",
                        self.TITLE_COLOR,
                        self.WIDTH // 2,
                        self.HEIGHT // 4,
                        self.TEXT_FONT,
                        self.HEIGHT // 10,
                    )
                    declaration2 = Graphics.Title(
                        self.screen,
                        self.PLAYER_NAMES[0] + " Won!",
                        self.TITLE_COLOR,
                        self.WIDTH // 2,
                        self.HEIGHT // 4 * 2,
                        self.TEXT_FONT,
                        self.HEIGHT // 10,
                    )
                elif game_state == -1:
                    declaration1 = Graphics.Title(
                        self.screen,
                        "Congratulations",
                        self.TITLE_COLOR,
                        self.WIDTH // 2,
                        self.HEIGHT // 4,
                        self.TEXT_FONT,
                        self.HEIGHT // 10,
                    )
                    declaration2 = Graphics.Title(
                        self.screen,
                        self.PLAYER_NAMES[1] + " Won!",
                        self.TITLE_COLOR,
                        self.WIDTH // 2,
                        self.HEIGHT // 4 * 2,
                        self.TEXT_FONT,
                        self.HEIGHT // 10,
                    )
                else:
                    declaration1 = Graphics.Title(
                        self.screen,
                        "It's a tie!",
                        self.TITLE_COLOR,
                        self.WIDTH // 2,
                        self.HEIGHT // 2,
                        self.TEXT_FONT,
                        self.HEIGHT // 10,
                    )
                    declaration2 = None

                instructions = Graphics.Title(
                    self.screen,
                    "press anywhere to exit...",
                    self.TITLE_COLOR,
                    self.WIDTH // 2,
                    self.HEIGHT // 6 * 5,
                    self.TEXT_FONT,
                    self.HEIGHT // 30,
                )

                ### RUNTIME ###
                running = True
                while running:
                    ### RENDER ###
                    # Render background
                    self.screen.fill(self.BACKGROUND_COLOR)

                    declaration1.render()
                    if declaration2:
                        declaration2.render()
                    instructions.render()

                    # Update the screen
                    pygame.display.flip()

                    ### EVENT HANDLING ###
                    for event in pygame.event.get():
                        # exiting game
                        if event.type == pygame.QUIT:
                            pygame.quit()
                            sys.exit()

                        # Keyboard press or Button press
                        if (
                            event.type == pygame.KEYDOWN
                            or event.type == pygame.MOUSEBUTTONDOWN
                        ):
                            # Render background
                            self.screen.fill(self.BACKGROUND_COLOR)

                            # Draw existing lines
                            visited = set()
                            for key, item in board.items():
                                for target in item:
                                    if target not in visited:
                                        pygame.draw.line(
                                            self.screen,
                                            self.GAME_BOARD_COLOR,
                                            points[key],
                                            points[target],
                                            LINE_WIDTH,
                                        )
                                        visited.add(key)

                            # Draw points
                            for key, point in points.items():
                                pygame.draw.circle(
                                    self.screen,
                                    self.SPECIAL_SPOTS_COLOR
                                    if key == pos
                                    or key
                                    in controller.logic.board_class.upper_goal_positions
                                    or key
                                    in controller.logic.board_class.lower_goal_positions
                                    else self.GAME_BOARD_COLOR,
                                    point,
                                    DOT_RADIUS,
                                )

                            # Update the screen
                            pygame.display.flip()

                            time.sleep(6)
                            running = False

            tutorial_popup()

            ### SET VARIABLES ###
            controller = Controller(
                self.DIFFICULTY,
                Controller.Util.load_dictionary(
                    "Random Dict ((1, 1), (1, 1)) (3000000)"
                )
                if self.DIFFICULTY[0][0] == 2 or self.DIFFICULTY[1][0] == 2
                else None,
                keras.models.load_model("CNN_Model.keras")
                if self.DIFFICULTY[0][0] == 3 or self.DIFFICULTY[1][0] == 3
                else None,
            )

            BOARD_SIZE = int(min(self.WIDTH, self.HEIGHT) * 0.7)
            ROWS, COLS = 7, 7

            score = [0, 0]

            score_board = Graphics.Title(
                self.screen,
                "Score",
                self.TITLE_COLOR,
                self.WIDTH - (self.WIDTH - BOARD_SIZE) // 4,
                self.HEIGHT // 2,
                self.TEXT_FONT,
                self.HEIGHT // 15,
            )

            DOT_RADIUS = int(BOARD_SIZE * 0.015)
            LINE_WIDTH = int(BOARD_SIZE * 0.01)

            # Set the margin of the board
            margin_x = (self.WIDTH - BOARD_SIZE) // 2
            margin_y = (self.HEIGHT - BOARD_SIZE) // 2

            # Set the size of cells (spaces between edges)
            cell_size = BOARD_SIZE // (max(ROWS, COLS) - 1)

            # Generate grid of dots (now centered)
            points = {
                (j, i): (x, y)
                for i, x in enumerate(
                    range(margin_x, margin_x + BOARD_SIZE + 1, cell_size)
                )
                for j, y in enumerate(
                    range(margin_y, margin_y + BOARD_SIZE + 1, cell_size)
                )
            }

            # Set game data
            board = controller.logic.board_class.BOARD
            pos = controller.logic.board_class.pos
            current_player = 0
            game_state = 2

            # Track who is currently going
            P_text = []
            P_text.append(
                Graphics.Title(
                    self.screen,
                    self.PLAYER_NAMES[0],
                    self.TURN_DECLARATION_COLOR1,
                    (self.WIDTH - BOARD_SIZE) // 4,
                    self.HEIGHT // 6 * 5,
                    self.TEXT_FONT,
                    self.HEIGHT // 15,
                )
            )
            P_text.append(
                Graphics.Title(
                    self.screen,
                    self.PLAYER_NAMES[1],
                    self.TURN_DECLARATION_COLOR2,
                    (self.WIDTH - BOARD_SIZE) // 4,
                    self.HEIGHT // 6,
                    self.TEXT_FONT,
                    self.HEIGHT // 15,
                )
            )

            # List possible moves
            possible_paths = controller.logic.board_class.find_all_paths(pos, board)

            # Track user input for the konami code
            input_sequence = []

            # Number of moves take in the last manual turn
            moves_taken = 0

            ### RUNTIME ###
            running = True
            while running:
                ### SET VARIABLES (LIVE) ###
                P_score_text = []
                P_score_text.append(
                    Graphics.Title(
                        self.screen,
                        str(self.PLAYER_NAMES[0] + " - " + str(score[0])),
                        self.TITLE_COLOR,
                        self.WIDTH - (self.WIDTH - BOARD_SIZE) // 4,
                        self.HEIGHT // 2 + self.HEIGHT // 6,
                        self.TEXT_FONT,
                        self.HEIGHT // 15,
                    )
                )
                P_score_text.append(
                    Graphics.Title(
                        self.screen,
                        str(self.PLAYER_NAMES[1] + " - " + str(score[1])),
                        self.TITLE_COLOR,
                        self.WIDTH - (self.WIDTH - BOARD_SIZE) // 4,
                        self.HEIGHT // 2 - self.HEIGHT // 6,
                        self.TEXT_FONT,
                        self.HEIGHT // 15,
                    )
                )

                ### RENDER ###
                # Render background
                self.screen.fill(self.BACKGROUND_COLOR)

                # Get mouse position
                mouse_pos = pygame.mouse.get_pos()

                # Draw existing lines
                visited = set()
                for key, item in board.items():
                    for target in item:
                        if target not in visited:
                            pygame.draw.line(
                                self.screen,
                                self.GAME_BOARD_COLOR,
                                points[key],
                                points[target],
                                LINE_WIDTH,
                            )
                            visited.add(key)

                # Draw points
                for key, point in points.items():
                    pygame.draw.circle(
                        self.screen,
                        self.SPECIAL_SPOTS_COLOR
                        if key == pos
                        or key in controller.logic.board_class.upper_goal_positions
                        or key in controller.logic.board_class.lower_goal_positions
                        else self.GAME_BOARD_COLOR,
                        point,
                        DOT_RADIUS,
                    )

                # Text rendering
                score_board.render()
                for i in range(2):
                    P_text[i].render()
                    P_score_text[i].render()

                # Draw a line to the cursor if it's a manual turn
                if controller.logic.Player[current_player].BRAIN[0] == 0:
                    # Draw line from current position to mouse
                    pygame.draw.line(
                        self.screen,
                        self.SPECIAL_SPOTS_COLOR,
                        points[pos],
                        mouse_pos,
                        LINE_WIDTH,
                    )

                # Update the screen
                pygame.display.flip()

                ### EVENT HANDLING ###
                # Agent movement
                if controller.logic.Player[current_player].BRAIN[0] != 0:
                    # Choose a path
                    path = controller.logic.Player[current_player].choose_target(
                        controller.logic.board_class, possible_paths
                    )

                    # Render the turn
                    controller.logic.board_class.commit_turn(path)

                    # Update values
                    board = controller.logic.board_class.BOARD.copy()
                    pos = controller.logic.board_class.pos
                    possible_paths = controller.logic.board_class.find_all_paths(
                        pos, board
                    )

                    # Switch the current player
                    P_text[current_player].TEXT_COLOR = self.TURN_DECLARATION_COLOR2
                    current_player = (current_player + 1) % 2
                    P_text[current_player].TEXT_COLOR = self.TURN_DECLARATION_COLOR1

                    # Check state
                    game_state = controller.logic.board_class.check_state()

                for event in pygame.event.get():
                    # exiting game
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()

                    # Button press
                    elif event.type == pygame.MOUSEBUTTONDOWN:
                        # If the player who's currently going is on manual
                        if controller.logic.Player[current_player].BRAIN[0] == 0:
                            # Check if the player pressed on a dot
                            for logic_point, graphic_point in points.items():
                                # If clicked a point and click is within accepted range
                                if (
                                    Graphics.Util.distance(graphic_point, event.pos)
                                    <= DOT_RADIUS
                                    and Graphics.Util.distance(
                                        points[pos], graphic_point
                                    )
                                    < cell_size * 1.8
                                ):
                                    flag = False
                                    for path in possible_paths:
                                        if logic_point == path[moves_taken]:
                                            flag = True

                                    if flag:
                                        possible_paths = [
                                            path
                                            for path in possible_paths
                                            if path[moves_taken] == logic_point
                                        ]

                                        controller.logic.board_class.commit_turn(
                                            [logic_point]
                                        )
                                        pos = controller.logic.board_class.pos

                                        moves_taken += 1

                                        if (
                                            len(possible_paths) == 1
                                            and len(possible_paths[0]) == moves_taken
                                        ):
                                            # Set the new game-state
                                            game_state = controller.logic.board_class.check_state()

                                            if game_state != 2:
                                                break

                                            # Update possible paths
                                            possible_paths = controller.logic.board_class.find_all_paths(
                                                pos, board
                                            )

                                            # Switch the current player
                                            P_text[
                                                current_player
                                            ].TEXT_COLOR = self.TURN_DECLARATION_COLOR2
                                            current_player = (current_player + 1) % 2
                                            P_text[
                                                current_player
                                            ].TEXT_COLOR = self.TURN_DECLARATION_COLOR1

                                            # Reset the number of moves that were done
                                            moves_taken = 0

                    # Keyboard press
                    elif event.type == pygame.KEYDOWN:
                        # ESC pressed -> exit current window
                        if event.key == pygame.K_ESCAPE:
                            running = False

                if game_state != 2:
                    declaration_popup()

                    controller.reset()

                    board = controller.logic.board_class.BOARD
                    pos = controller.logic.board_class.pos
                    possible_paths = controller.logic.board_class.find_all_paths(
                        pos, board
                    )

                    if game_state == 1:
                        score[0] += 1
                    elif game_state == -1:
                        score[1] += 1

                    current_player = 0
                    game_state = 2
                    moves_taken = 0

        ### RUNTIME ###
        running = True
        while running:
            ### SET VARIABLES (LIVE) ###
            title = Graphics.Title(
                self.screen,
                "Paper Soccer",
                self.TITLE_COLOR,
                self.WIDTH // 2,
                self.HEIGHT // 3,
                self.TEXT_FONT,
                self.HEIGHT // 5,
            )

            start_button = Graphics.Button(
                self.screen,
                "Play",
                self.WIDTH // 2,
                self.HEIGHT // 5.5 * 3,
                self.WIDTH // 4,
                self.HEIGHT // 10,
                self.BUTTON_RECT_COLOR,
                self.BUTTON_TEXT_COLOR,
                self.TEXT_FONT,
                self.HEIGHT // 11,
                border_radius=10,
                ADJ_RECT_COLOR=self.ADJ_RECT_COLOR,
                ADJ_TEXT_COLOR=self.ADJ_TEXT_COLOR,
            )

            settings_button = Graphics.Button(
                self.screen,
                "Settings",
                self.WIDTH // 2,
                self.HEIGHT // 5.5 * 3 + self.HEIGHT // 7,
                self.WIDTH // 4,
                self.HEIGHT // 10,
                self.BUTTON_RECT_COLOR,
                self.BUTTON_TEXT_COLOR,
                self.TEXT_FONT,
                self.HEIGHT // 11,
                border_radius=10,
                ADJ_RECT_COLOR=self.ADJ_RECT_COLOR,
                ADJ_TEXT_COLOR=self.ADJ_TEXT_COLOR,
            )

            quit_button = Graphics.Button(
                self.screen,
                "Quit",
                self.WIDTH // 2,
                self.HEIGHT // 5.5 * 3 + self.HEIGHT // 7 * 2,
                self.WIDTH // 4,
                self.HEIGHT // 10,
                self.BUTTON_RECT_COLOR,
                self.BUTTON_TEXT_COLOR,
                self.TEXT_FONT,
                self.HEIGHT // 11,
                border_radius=10,
                ADJ_RECT_COLOR=self.ADJ_RECT_COLOR,
                ADJ_TEXT_COLOR=self.ADJ_TEXT_COLOR,
            )

            # Render background
            self.screen.fill(self.BACKGROUND_COLOR)

            # Get mouse position
            mouse_pos = pygame.mouse.get_pos()

            # Render title
            title.render()

            # Render buttons
            start_button.render(mouse_pos)
            settings_button.render(mouse_pos)
            quit_button.render(mouse_pos)

            # Update screen
            pygame.display.flip()

            ### EVENT HANDLING ###
            for event in pygame.event.get():
                # Exiting game
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                # Button press
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    # Quit was pressed -> Save settings and quit
                    if quit_button.button_rect.collidepoint(event.pos):
                        self.save_settings()
                        pygame.quit()
                        sys.exit()

                    # Settings was pressed -> Open settings screen
                    elif settings_button.button_rect.collidepoint(event.pos):
                        settings_screen()
                    # Play was pressed -> Open game screen
                    elif start_button.button_rect.collidepoint(event.pos):
                        game_screen()

    class Button:  # 1
        """A class used for generating buttons with various status"""

        def __init__(
            self,
            SCREEN,
            LABEL,
            X,
            Y,
            W,
            H,
            RECT_COLOR,
            TEXT_COLOR,
            FONT,
            TEXT_SIZE,
            border_radius=20,
            active=True,
            ADJ_RECT_COLOR=None,
            ADJ_TEXT_COLOR=None,
        ):
            """
            :param SCREEN: The screen on which the button is displayed.
            :param LABEL: The text on the button.
            :param X: Horizontal position.
            :param Y: Vertical position.
            :param W: Border width.
            :param H: Border height.
            :param RECT_COLOR: Surrounding color.
            :param TEXT_COLOR: Text color.
            :param FONT: The font for the text.
            :param TEXT_SIZE: The size of the text.
            :param border_radius: The roughness of the edges on the button.
            :param active: Button status.
            :param ADJ_RECT_COLOR: The hover-color of the button
            :param ADJ_TEXT_COLOR: The hover-color of the text
            """
            ## Assign given values ##
            self.SCREEN = SCREEN
            self.LABEL = LABEL
            self.X = X - W // 2  # Avoid the width offset
            self.Y = Y - H // 2  # Avoid the height offset
            self.W = W
            self.H = H
            self.RECT_COLOR = RECT_COLOR
            self.TEXT_COLOR = TEXT_COLOR
            self.FONT = (
                pygame.font.Font(FONT, TEXT_SIZE) if isinstance(FONT, str) else FONT
            )  # Generate the font
            self.border_radius = border_radius
            self.active = active

            # Define the rectangle that contains the button
            self.button_rect = pygame.Rect(self.X, self.Y, self.W, self.H)
            self.ADJ_RECT_COLOR = (
                Graphics.Util.brightness_adjustment(self.RECT_COLOR, 1.5)
                if not ADJ_RECT_COLOR
                else ADJ_RECT_COLOR
            )
            self.ADJ_TEXT_COLOR = (
                Graphics.Util.brightness_adjustment(self.TEXT_COLOR, 0.5)
                if not ADJ_TEXT_COLOR
                else ADJ_TEXT_COLOR
            )

        def render(self, mouse_pos):
            """Render the button on-screen. Includes a hover effect if necessary."""
            if not self.active:
                return

            # Set the color factor for the button depending on button collision
            collision_status = self.button_rect.collidepoint(mouse_pos)

            # Draw a rectangle around the button
            pygame.draw.rect(
                self.SCREEN,
                self.ADJ_RECT_COLOR if collision_status else self.RECT_COLOR,
                self.button_rect,
                border_radius=self.border_radius,
            )

            # Draw the text
            text = self.FONT.render(
                self.LABEL,
                True,
                self.ADJ_TEXT_COLOR if collision_status else self.TEXT_COLOR,
            )

            # Get the position of the button
            text_pos = text.get_rect(center=self.button_rect.center)

            # Render the text
            self.SCREEN.blit(text, text_pos)

        def toggle(self, active=None):
            """Toggle the status of the button."""
            self.active = active if active is not None else not self.active

    class Switch:  # 1
        """A class used for generating switched with an array modes embedded into them."""

        def __init__(
            self,
            SCREEN,
            LABELS,
            X,
            Y,
            W,
            H,
            RECT_COLOR,
            TEXT_COLOR,
            FONT,
            TEXT_SIZE,
            border_radius=20,
            active=True,
            current=0,
            ADJ_RECT_COLOR=None,
            ADJ_TEXT_COLOR=None,
        ):  # FIX MAY BE REQUIRED
            """
            :param SCREEN: The screen on which the switch is displayed.
            :param LABELS: The text on the button.
            :param X: Horizontal position.
            :param Y: Vertical position.
            :param W: Border width.
            :param H: Border height.
            :param RECT_COLOR: Surrounding color.
            :param TEXT_COLOR: Text color.
            :param FONT: The font for the text.
            :param TEXT_SIZE: The size of the text.
            :param border_radius: The roughness of the edges on the Switch.
            :param active: Switch status.
            :param current: The current mode of the switch.
            """
            ## Assign given values ##
            self.active = active
            self.current = current

            ## Assign additional values ##
            # Number of modes in the Switch
            self.MODES_NUM = len(LABELS)
            # The modes in the switch
            self.MODES = []

            for i, LABEL in enumerate(LABELS):
                self.MODES.append(
                    Graphics.Button(
                        SCREEN,
                        LABEL,
                        X,
                        Y,
                        W,
                        H,
                        RECT_COLOR,
                        TEXT_COLOR,
                        pygame.font.Font(FONT, TEXT_SIZE),
                        TEXT_SIZE,
                        active=self.current == i,
                        border_radius=border_radius,
                        ADJ_RECT_COLOR=ADJ_RECT_COLOR,
                        ADJ_TEXT_COLOR=ADJ_TEXT_COLOR,
                    )
                )
            #
            # The current mode (for faster access)
            self.MODE = self.MODES[self.current]

        def render(self, mouse_pos):
            """Render the current switch mode on-screen. Includes a hover effect if necessary."""
            if not self.active:
                return

            self.MODES[self.current].render(mouse_pos)

        def switch(self):
            """Switch to the next mode."""
            # Toggle the current mode
            self.MODES[self.current].toggle(False)
            # Move to the next mode
            self.current = (self.current + 1) % self.MODES_NUM
            # Toggle the new mode
            self.MODES[self.current].toggle(True)
            # Set the current mode
            self.MODE = self.MODES[self.current]

        def toggle(self, active=None):
            """Toggle the status of the switch."""
            self.active = active if active is not None else not self.active

    class Title:  # 0.5
        """A class for displaying titles."""

        def __init__(self, SCREEN, LABEL, TEXT_COLOR, X, Y, FONT, TEXT_SIZE):
            """
            :param SCREEN: The screen on which the switch is displayed.
            :param LABEL: The text.
            :param TEXT_COLOR: The color of the text.
            :param X: Horizontal placement.
            :param Y: Vertical Placement.
            :param FONT: The font of the text.
            :param TEXT_SIZE: The size of the text.
            """
            ## Assign given values ##
            self.SCREEN = SCREEN
            self.LABEL = LABEL
            self.TEXT_COLOR = TEXT_COLOR
            self.X = X
            self.Y = Y
            self.FONT = pygame.font.Font(FONT, TEXT_SIZE)  # Generate the font

        def render(self, custom=False):
            if not custom:
                # Draw the title
                title = self.FONT.render(self.LABEL, True, self.TEXT_COLOR)

                # Get the title placement
                title_pos = title.get_rect(center=(self.X, self.Y))

                # Render the title
                self.SCREEN.blit(title, title_pos)
                return

            # Split the label into lines based on '\n'
            lines = self.LABEL.split("\n")

            # Calculate the total height of the text block
            line_height = self.FONT.get_height()
            total_height = line_height * len(lines)

            # Start drawing so the block is vertically centered on self.Y
            for i, line in enumerate(lines):
                # Render each line
                rendered_line = self.FONT.render(line, True, self.TEXT_COLOR)

                # Calculate the position for this line
                line_pos = rendered_line.get_rect(
                    center=(self.X, self.Y - total_height // 2 + i * line_height)
                )

                # Draw the line
                self.SCREEN.blit(rendered_line, line_pos)

    class Util:
        """A class for Graphics-related utilities."""

        @staticmethod
        def brightness_adjustment(RGBA, factor):
            """
            Adjust the brightness of an RGBA color.
            """
            return tuple(
                min(255, max(0, channel + 255 * factor)) for channel in RGBA[:3]
            ) + (RGBA[3],)

        @staticmethod
        def distance(point1, point2):  # 0
            """Calculate the distance between two given points."""
            return math.sqrt(
                (point2[0] - point1[0]) ** 2 + (point2[1] - point1[1]) ** 2
            )


""" Controller """


class Controller:
    """
    A bridge between the UI/Admin and the Logic.
    This class can access and modify the data inside Logic in order to
    simulate games or write and manipulate a dictionary.
    It's also used to run processes in Logic.
    """

    def __init__(self, DIFFICULTY, DICTIONARY=None, MODEL=None):
        self.logic = Logic(DIFFICULTY, DICTIONARY, MODEL)

    def reset(self):  # 0
        """Reset the values in the logic to bring the game back to default."""
        # Create a new empty board
        self.logic.board_class.BOARD = self.logic.board_class.generate_empty_board()
        # Set the current position as the center of the board
        self.logic.board_class.pos = self.logic.board_class.center

    def gather_one_game(self):  # 1
        """Simulate a single game and return the data. The data is returned as list(dict())"""
        data = []
        game_state = 2
        while game_state == 2:
            # Each player gets a turn
            for i in range(2):
                # Find all the possible moves for this turn
                possible_targets = self.logic.board_class.find_all_paths(
                    self.logic.board_class.pos, self.logic.board_class.BOARD
                )
                # Commit a turn by P1
                target = self.logic.Player[i].choose_target(
                    self.logic.board_class, possible_targets
                )

                # Render the move
                self.logic.board_class.commit_turn(target)

                # Collect the data
                data.append(copy.deepcopy(self.logic.board_class.BOARD))

                # Update game state
                game_state = self.logic.board_class.check_state()

                # Quit the game loop if the game is finished
                if game_state != 2:
                    break

        return data, game_state

    def gather_x_games(self, x, loading_screen=True):  # 0
        """
        Simulate X number of games and gather the data from each game on each board.
        Returns the data as list(list(dict())
        """
        global_data = []
        for _ in tqdm(range(x), desc="Simulating Games", disable=not loading_screen):
            data = self.gather_one_game()
            global_data.append(data)
            self.reset()

        return global_data

    class Util:
        """A class for Controller-related utilities."""

        @staticmethod
        def save_dictionary(dictionary, name):  # 0
            """Save the dictionary as a .pkl file."""
            with open(name, "wb") as f:
                pickle.dump(dictionary, f)

        @staticmethod
        def load_dictionary(path):  # 0
            """Read and load a dictionary saved in a .pkl file."""
            with open(path, "rb") as f:
                dictionary = pickle.load(f)

            return dictionary

        @staticmethod
        def merge_dictionaries(dict_list):  # 0
            """
            Merge several dictionaries into one.
            A set of dictionaries is preferable for speed.
            """
            main_dict = {}
            for dictionary in dict_list:
                # Iterate over items in dictionary
                for key, (score, appearances) in dictionary.items():
                    if key not in main_dict:  # Add a new items into
                        main_dict[key] = (score, appearances)
                    else:  # Merge values if the item exists in both
                        t_score, t_appearances = main_dict[key]
                        main_dict[key] = Util.weighted_average(
                            score, t_score, appearances, t_appearances
                        )

            return main_dict
            # You have no idea how I hate this part.
            # A single tab made me redo the entire process of writing the dictionary because
            # this stupid function (and even chat-GPT didn't notice that on 4 rechecks) was only merging
            # the first dictionary with itself.
            # Ruined hours of simulations.
            # From here on out I'll start bookmarking every single return statement.
            # Hours of sleepless nights, WASTED!

        @staticmethod
        def generate_dictionary(data, gamma, loading_screen=True):  # 1
            """
            Generate a dictionary from game data.
            The dictionary is a list of boards represented by a 2D list where each slot is an integer
            depicting the number of lines that were connected to this edge.
            """
            dictionary = {}
            # Iterate over games and get their respective states
            for game, state in tqdm(
                data, desc="Generating Dictionary", disable=not loading_screen
            ):
                # Iterate over boards in each game and get their respective number (for score)
                for i, board in enumerate(game):
                    # Make a key out of list_board and generate a score for the board
                    tuple_board = tuple(
                        map(tuple, Logic.Board.Util.to_numpy(board).tolist())
                    )
                    score = state * gamma ** (len(game) - 1 - i)

                    # Add the board to the dictionary or embed it to an existing board if there is such
                    if tuple_board not in dictionary:
                        dictionary[tuple_board] = (score, 1)
                    else:
                        t_score, t_appearances = dictionary[tuple_board]

                        dictionary[tuple_board] = Util.weighted_average(
                            score, t_score, 1, t_appearances
                        )

            return dictionary


class Logic:
    """
    The computing section of the program. This class serves as a data storage
    and doubles as a library for calculations and functions that are used for various parts
    or the project.
    """

    def __init__(self, BRAINS, DICTIONARY, MODEL):  # 1
        """
        :param BRAINS: The brains settings of the players.
        :param DICTIONARY: The dictionary that the brains are using.
        """
        # Set board
        self.board_class = Logic.Board()

        # Set players
        self.Player = []
        self.Player.append(Logic.Player(1, BRAINS[0], DICTIONARY, MODEL))
        self.Player.append(Logic.Player(-1, BRAINS[1], DICTIONARY, MODEL))

    class Board:
        """The class that saves information about the game-board."""

        def __init__(self):  # 2
            # Define board size
            self.HEIGHT, self.WIDTH = (7, 7)

            self.BOARD = self.generate_empty_board()

            # Define the center of the board
            self.center = (self.HEIGHT // 2, self.WIDTH // 2)
            # Define the starting position as the board-center
            self.pos = self.center

            # Define the offsets for possible movement directions
            self.offsets = {
                (-1, 0),  # Up
                (-1, 1),  # Up-right
                (0, 1),  # Right
                (1, 1),  # Down-right
                (1, 0),  # Down
                (1, -1),  # Down-left
                (0, -1),  # Left
                (-1, -1),  # Up-left
            }

            # Define goal positions for a faster state_check
            mid = self.WIDTH // 2
            t_height = self.HEIGHT - 1
            goal_offset = {mid - 1, mid, mid + 1}
            self.upper_goal_positions = frozenset((0, pos) for pos in goal_offset)
            self.lower_goal_positions = frozenset(
                (t_height, pos) for pos in goal_offset
            )

        def __str__(self):  # 0
            board_str = ""
            for i in range(self.HEIGHT):
                row = ""
                for j in range(self.WIDTH):
                    key = (i, j)
                    # If no connections, display a dot; otherwise, show the number of connections
                    row += (
                        str(len(self.BOARD[key])) if len(self.BOARD[key]) > 0 else "."
                    )
                board_str += row + "\n"
            return board_str

        def generate_empty_board(self):  # 5-10
            """Create a board (a directionless graph)"""
            board = Logic.Board.Util.generate_graph(self.HEIGHT, self.WIDTH)
            t_height = self.HEIGHT - 1
            t_width = self.WIDTH - 1
            # add the border of the board
            for i in range(self.HEIGHT):
                if i < t_height:  # Vertical edges at left and right boundaries
                    t_i = i + 1
                    board[(i, 0)].add((t_i, 0))
                    board[(t_i, 0)].add((i, 0))
                    board[(i, t_width)].add((t_i, t_width))
                    board[(t_i, t_width)].add((i, t_width))

            for j in range(self.WIDTH):
                if j < t_width:  # Horizontal edges at top and bottom boundaries
                    t_j = j + 1
                    board[(0, j)].add((0, t_j))
                    board[(0, t_j)].add((0, j))
                    board[(t_height, j)].add((t_height, t_j))
                    board[(t_height, t_j)].add((t_height, j))

            return board

        def commit_turn(self, targets):  # 2-3
            """
            Iterate over targets and render each step in the list of moves.
            The input must be a list even if it's a single move.
            """
            if targets is None:
                return
            for target in targets:
                self.BOARD[self.pos].add(target)
                self.BOARD[target].add(self.pos)
                self.pos = target

        def find_all_paths(self, pos, BOARD):  # 120-150
            """
            Recursively finds all possible target combinations by iterating over every possible move.
            """

            def set_of_targets():  # 2
                return {
                    (ny, nx)  # Create a list of target positions for each possible move
                    for dy, dx in self.offsets
                    if (ny := y + dy, nx := x + dx) in BOARD and (ny, nx) not in edge
                }

            y, x = pos
            edge = BOARD[(y, x)]

            # Generate all possible moves from the current position
            targets = set_of_targets()
            all_combinations = []

            # Iterate over each target and recursively explore further moves
            for target in targets:
                BOARD[target].add(pos)
                BOARD[pos].add(target)

                # If no moves or state check fails, skip the check for moves in that target
                if len(BOARD[target]) == 1 or self.check_state(target, BOARD) != 2:
                    BOARD[target].remove(pos)
                    BOARD[pos].remove(target)
                    all_combinations.append([target])
                    continue

                # Create a list of all the possible moves in the future
                next_combinations = self.find_all_paths(target, BOARD)

                BOARD[target].remove(pos)
                BOARD[pos].remove(target)

                # append all the possible moves in the future to the current position
                for comb in next_combinations:
                    all_combinations.append([target] + comb)

            # Return all combinations of moves found
            return all_combinations

        def check_state(self, pos=None, board=None):  # 20-30
            """Return the current state of the game."""
            pos = pos if pos else self.pos
            board = board if board else self.BOARD

            if pos in self.upper_goal_positions:
                return 1
            if pos in self.lower_goal_positions:
                return -1

            # Check for stalemate (uses a modified part of find_all_paths for efficiency)
            edge = board[pos]
            for dy, dx in self.offsets:
                if (ny := pos[0] + dy, nx := pos[1] + dx) in board and (
                    ny,
                    nx,
                ) not in edge:
                    return 2

            return 0

        class Util:
            """Utility functions for the Board Class."""

            @staticmethod
            def generate_graph(height, width):  # 0
                """Generate an empty graph with the given height and width."""
                graph = {}
                for i in range(height):
                    for j in range(width):
                        graph[(i, j)] = set()

                return graph

            @staticmethod
            def to_numpy(board):  # 0
                """Convert a dictionary that defines a board into a numpy array.
                It's useful for complex operations and optimization."""
                key = np.zeros((7, 7), dtype=np.int8)
                for (y, x), values in board.items():
                    key[y, x] = len(values)
                return key

    class Player:
        """The class that saves information about the Player."""

        def __init__(self, FACTOR, BRAIN, DICTIONARY=None, MODEL=None):
            """
            :param BRAIN: The settings of the CPU for the player.
            :param FACTOR: Defines the position of the player on the board, helps with calculating score.
            :param DICTIONARY: The dictionary that the brain uses for selecting moves.
            """
            ## Assign given values ##
            self.FACTOR = FACTOR
            self.BRAIN = BRAIN
            self.DICTIONARY = DICTIONARY
            self.MODEL = MODEL

        def choose_target(self, board_class, possible_paths, target=None):
            """
            Chooses the next move using one of several calculation methods.
            To find that move the function requires a board_class and a set of possible moves.
            returns -1 if the move is illegal or there are no moves available.
            (Target must be list() if in manual).
            """

            ## BRAINS ##
            def manual():
                """Manually controlled player."""
                for path in possible_paths:
                    if path == target[0]:
                        return target
                return None

            def random_path():
                """Select a random move out of the list of available targets."""
                # Use single-turn prediction if selected
                if self.BRAIN[1] == 1:
                    for path in possible_paths:
                        if board_class.check_state(path[-1]) == self.FACTOR:
                            return path

                return random.choice(possible_paths)

            def dictionary():
                """Select a move using a dictionary."""
                # Use single-turn prediction if selected
                if self.BRAIN[1] == 1:
                    for path in possible_paths:
                        if board_class.check_state(path[-1]) == self.FACTOR:
                            return path

                # define the minimum score for the dictionary to be used
                max_score = 0
                # select a random move in case there won't be a better one
                best_path = random_path()

                for path in possible_paths:
                    t_board = copy.deepcopy(board_class)
                    t_board.commit_turn(path)

                    key = tuple(
                        map(
                            tuple,
                            np.flipud(
                                Logic.Board.Util.to_numpy(t_board.BOARD)
                            ).tolist(),
                        )
                    )

                    if key in self.DICTIONARY:
                        score = self.DICTIONARY[key][0] * self.FACTOR * (-1)
                        if score > max_score:
                            max_score = score
                            best_path = path

                return best_path

            def CNN():
                if self.BRAIN[1] == 1:
                    for path in possible_paths:
                        if board_class.check_state(path[-1]) == self.FACTOR:
                            return path

                max_score = float("-inf")
                best_path = possible_paths[0]
                for path in possible_paths:
                    t_board = copy.deepcopy(board_class)
                    t_board.commit_turn(path)

                    key = np.array(
                        tuple(
                            map(
                                tuple, Logic.Board.Util.to_numpy(t_board.BOARD).tolist()
                            )
                        )
                    ).reshape(-1, 7, 7, 1)

                    score = self.MODEL.predict(key, verbose=0) * self.FACTOR

                    if score > max_score:
                        max_score = score
                        best_path = path

                return best_path

            if self.BRAIN[0] == 0:
                return manual()
            if self.BRAIN[0] == 1:
                return random_path()
            if self.BRAIN[0] == 2:
                return dictionary()
            if self.BRAIN[0] == 3:
                return CNN()


class Util:
    """A class for general-purpose utility functions."""

    @staticmethod
    def weighted_average(num1, num2, appearances1, appearances2):  # 0
        """
        Calculate the weighted average of two given numbers (and their appearances).
        Return a list that contains the new average and the total of appearances.
        """
        total_appearances = appearances1 + appearances2
        weighted_score = (
            (num1 * appearances1) + (num2 * appearances2)
        ) / total_appearances

        return weighted_score, total_appearances

    @staticmethod
    def stats(global_data):  # 5
        """Receive data about boards and calculate general statistics"""
        games_num = len(global_data)
        boards_num = (
            sum(
                len(items)
                for data in global_data
                for keys, items in data[0][-1].items()
            )
            / 2
            - 24
        )
        average_game_length = boards_num / games_num

        P1_win_rate = P2_win_rate = tie_rate = 0
        for data in global_data:
            if data[1] == 1:
                P1_win_rate += 1
            elif data[1] == -1:
                P2_win_rate += 1
            elif data[1] == 0:
                tie_rate += 1

        mismatches = 0
        for game, state in global_data:
            last_board = game[-1]
            check_state = Util.check_state_for_key(last_board)

            if state != check_state:
                mismatches += 1

        print(f"Number of games: {games_num}")
        print(f"Number of boards: {boards_num}")
        print(f"Average turns per game: {average_game_length:.2f}")

        print("Win/Loss Ratio:")
        print(f"P1 win rate: {P1_win_rate} ({P1_win_rate / games_num:.2%})")
        print(f"P2 win rate: {P2_win_rate} ({P2_win_rate / games_num:.2%})")
        print(f"Tie rate: {tie_rate} ({tie_rate / games_num:.2%})")

        print(f"Number of mismatched states: {mismatches}")

    @staticmethod
    def check_state_for_key(board):  # 20-30
        """Return the current state of the game."""
        mid = 7 // 2
        t_height = 7 - 1
        goal_offset = {mid - 1, mid, mid + 1}
        upper_goal_positions = frozenset((0, pos) for pos in goal_offset)
        lower_goal_positions = frozenset((t_height, pos) for pos in goal_offset)

        for item in upper_goal_positions:
            if len(board[item]) > 2:
                return 1
        for item in lower_goal_positions:
            if len(board[item]) > 2:
                return -1
        return 0


# The testing branch - here I do test-runs
# dictionary = Controller.Util.load_dictionary("Random Dict ((1, 1), (1, 1)) (3000000)")
# print(len(dictionary))

"""
for i in range(50):
    controller = Controller(((1, 1), (1, 1)))
    data = controller.gather_x_games(100000)
    Util.stats(data)

    dictionary = Controller.Util.generate_dictionary(data, 0.8)

    Controller.Util.save_dictionary(data, f"Dict((1,1),(1,1))(100K)(0.8)[{i}]")
"""

"""
dicts = []
for i in range(1, 50):
    dictionary = Controller.Util.load_dictionary(f"Dict((1,1),(1,1))(100K)(0.8)[{i}]")
    dicts.append(Controller.Util.merge_dictionaries(dictionary))
    dictionary.clear()

dicts = Controller.Util.merge_dictionaries(dicts)

Controller.Util.save_dictionary(data, f"Dict((1,1),(1,1))(5M)(0.8)")
"""
game = Graphics()
game.run()
