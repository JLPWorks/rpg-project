import pygame, pygame_gui
import config
import src.utils as utils

SCREEN_WIDTH = config.SCREEN_WIDTH
SCREEN_HEIGHT = config.SCREEN_HEIGHT

class UIController:
    def __init__(self, state):
        self.state = state
        self.ui = None
        self.message = None
    
    def close_ui(self):
        if self.ui:
            self.ui.close()
    
    def main_menu_ui(self):
        self.ui = MainMenuUI(self.state)
        
    def new_game_ui(self):
        self.ui = NewGameUI(self.state)
        
    def gameplay_ui(self):
        self.ui = GameplayUI(self.state)
        
    def create_message(self, text):
        self.message = MessageWindow(self.state, text)
        
    def raise_error(self):
        self.create_message("ERROR! CHECK THE LOGS FOR DETAILS!")
    
    def wip_message(self):
        self.create_message("WIP")
        
class MainMenuUI:
    def __init__(self, state):
        self.state = state
        self.ui_manager = state.ui_manager
        
        self.container = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT),
            manager=self.ui_manager,
            starting_height=1,
            object_id=pygame_gui.core.ObjectID(class_id="@transparent_panel")
        )
        self.buttons = []
        
        items = [
            ("New Game", self.state.new_game),
            ("Load Game", self.state.ui_controller.wip_message),
            ("Settings", self.state.ui_controller.wip_message),
            ("Quit", self.state.quit_game)
        ]
        
        y = SCREEN_HEIGHT // 3
        for item in items:
            btn = pygame_gui.elements.UIButton(
                relative_rect=pygame.Rect(0, y, 250, 50),
                text=item[0],
                manager=self.ui_manager,
                container=self.container,
                command=item[1],
                anchors={"centerx": "centerx"}
            )
            self.buttons.append(btn)
            
            y += 75
    
    def close(self):
        self.container.kill()
        
class NewGameUI:
    def __init__(self, state):
        self.state = state
        self.ui_manager = state.ui_manager
        
        self.container = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT),
            manager=self.ui_manager,
            starting_height=1,
            object_id=pygame_gui.core.ObjectID(class_id="@transparent_panel")
        )        
        
        self.left_labels = []
        self.right_labels = []
        self.inputs = {}
        self.buttons = []
        self.stats = {}
        
        x = SCREEN_WIDTH // 9
        y = SCREEN_HEIGHT // 6
        
        labels = ["NAME", "RACE", "SEX", "APPEARANCE", "TRAITS", "START WORLD"]
        for label in labels:
            element = pygame_gui.elements.UILabel(
                relative_rect=pygame.Rect(x, y, 250, 50),
                text=label,
                manager=self.ui_manager,
                container=self.container
            )
            self.left_labels.append(element)            
            y += 100
            
        x += 200
        y = SCREEN_HEIGHT // 6
        
        self.inputs["name"] = pygame_gui.elements.UITextEntryLine(
            relative_rect=pygame.Rect(x, y, 250, 50),
            manager=self.ui_manager,
            container=self.container
        )
        y += 100
        
        self.inputs["race"] = pygame_gui.elements.UIDropDownMenu(
            relative_rect=pygame.Rect(x, y, 200, 50),
            options_list=[("", "")],
            starting_option=("", ""),
            manager=self.ui_manager,
            container=self.container
        )
        y += 100
        
        self.inputs["sex"] = pygame_gui.elements.UIDropDownMenu(
            relative_rect=pygame.Rect(x, y, 200, 50),
            options_list=[("", ""), ("Male", "male"), ("Female", "female")],
            starting_option=("", ""),
            manager=self.ui_manager,
            container=self.container
        )
        y += 100
        
        self.inputs["appearance"] = pygame_gui.elements.UITextEntryLine(
            relative_rect=pygame.Rect(x, y, 450, 50),
            manager=self.ui_manager,
            container=self.container
        )
        y += 100
        
        self.inputs["traits"] = pygame_gui.elements.UITextEntryLine(
            relative_rect=pygame.Rect(x, y, 450, 50),
            manager=self.ui_manager,
            container=self.container
        )
        y += 100
        
        self.inputs["world"] = pygame_gui.elements.UIDropDownMenu(
            relative_rect=pygame.Rect(x, y, 200, 50),
            options_list=[("", "")],
            starting_option=("", ""),
            manager=self.ui_manager,
            container=self.container
        )
        
        y = SCREEN_HEIGHT // 6
        
        items = [
            ("str", "STRENGTH"),
            ("dex", "DEXTERITY"),
            ("con", "CONSTITUTION"), 
            ("int", "INTELLIGENCE"),
            ("wis", "WISDOM"),
            ("cha", "CHARISMA")
        ]
        for item in items:
            x = int(SCREEN_WIDTH // 9 * 5.5)
            label = pygame_gui.elements.UILabel(
                relative_rect=pygame.Rect(x, y, 250, 50),
                text=item[1],
                manager=self.ui_manager,
                container=self.container
            )
            self.right_labels.append(label)
            
            x += 200
            self.stats[item[0]] = pygame_gui.elements.UITextBox(
                relative_rect=pygame.Rect(x, y, 80, 50),
                html_text="0",
                manager=self.ui_manager,
                container=self.container,
                object_id=pygame_gui.core.ObjectID(class_id="@stat_box")
            )
            
            x += 100
            button = pygame_gui.elements.UIButton(
                relative_rect=pygame.Rect(x, y+5, 40, 40),
                text="+",
                manager=self.ui_manager,
                container=self.container,
                command=utils.make_callback(self.state.increase_attr, item[0])
            )
            self.buttons.append(button)
            
            x += 60
            button = pygame_gui.elements.UIButton(
                relative_rect=pygame.Rect(x, y+5, 40, 40),
                text="-",
                manager=self.ui_manager,
                container=self.container,
                command=utils.make_callback(self.state.decrease_attr, item[0])
            )
            self.buttons.append(button)
            
            y += 100
            
        button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(x, y+20, 150, 50),
            text="START",
            manager=self.ui_manager,
            container=self.container,
            command=self.state.start_new_game
        )
        self.buttons.append(button)
        
        self.popup = None
        self.pause_menu = PauseMenu(self.state)
        self.pause_menu.hide()
    
    def clear_race_options(self):
        rect = self.inputs["race"].get_relative_rect()
        self.inputs["race"].kill()        
        self.inputs["race"] = pygame_gui.elements.UIDropDownMenu(
            relative_rect=rect,
            options_list=[("", "")],
            starting_option=("", ""),
            manager=self.ui_manager,
            container=self.container
        )
    
    def open_pause_menu(self):
        self.popup = self.pause_menu
        self.popup.show()
        
    def close_popup(self):
        self.popup.hide()
    
    def close(self):
        self.pause_menu.close()
        self.container.kill()
        
class GameplayUI:
    def __init__(self, state):
        self.state = state
        self.ui_manager = state.ui_manager
        
        self.container = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT),
            manager=self.ui_manager,
            starting_height=1,
            object_id=pygame_gui.core.ObjectID(class_id="@transparent_panel")
        )
        
        width = SCREEN_WIDTH // 2
        height = SCREEN_HEIGHT // 4
        
        y = -(height + 55)
        self.text_box = pygame_gui.elements.UITextBox(
            relative_rect=pygame.Rect(0, y, width, height),
            html_text ="",
            manager=self.ui_manager,
            container=self.container,
            anchors={"centerx": "centerx", "bottom": "bottom"}
        )
        self.text_input = pygame_gui.elements.UITextEntryLine(
            relative_rect=pygame.Rect(0, -55, width, 50),
            manager=self.ui_manager,
            container=self.container,
            anchors={"centerx": "centerx", "bottom": "bottom"}
        )        

        self.action_panel = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(80, 160, 250, 400),
            manager=self.ui_manager,
            container=self.container
        )    
        self.left_scrollable = pygame_gui.elements.UIScrollingContainer(
            relative_rect=pygame.Rect(0, 0, 250, 400),
            allow_scroll_x=False,
            manager=self.ui_manager,
            container=self.action_panel
        )
        
        self.npc_panel = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(-350, 120, 300, 500),
            manager=self.ui_manager,
            container=self.container,
            anchors={"right": "right"}
        )        
        self.right_scrollable = pygame_gui.elements.UIScrollingContainer(
            relative_rect=pygame.Rect(0, 0, 300, 500),
            allow_scroll_x=False,
            manager=self.ui_manager,
            container=self.npc_panel
        )
        
        self.time_label = pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect(0, 30, 150, 20),
            text="",
            manager=self.ui_manager,
            container=self.container,
            anchors={"centerx": "centerx", "top": "top"}
        )
        
        self.shortcuts_panel = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(-280, -120, 200, 300),
            manager=self.ui_manager,
            container=self.container,
            anchors={"bottom": "bottom", "right": "right"},
            object_id=pygame_gui.core.ObjectID(class_id="@transparent_panel")
        )        
        self.worldmap_btn = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(0, 0, 30, 30),
            text="M",
            manager=self.ui_manager,
            container=self.shortcuts_panel,
            command=self.state.open_world_map
        )
        self.worldmap_label = pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect(40, 0, 200, 30),
            text="World Map",
            manager=self.ui_manager,
            container=self.shortcuts_panel
        )
        self.inventory_btn = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(0, 40, 30, 30),
            text="I",
            manager=self.ui_manager,
            container=self.shortcuts_panel,
            command=self.state.open_inventory
        )
        self.inventory_label = pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect(40, 40, 200, 30),
            text="Inventory",
            manager=self.ui_manager,
            container=self.shortcuts_panel
        )
        
        self.popup = None
        self.pause_menu = PauseMenu(self.state)
        self.pause_menu.hide()
        self.world_map = WorldMap(self.state)
        self.world_map.hide()
        self.inventory = Inventory(self.state)
        self.inventory.hide()
        self.event_window = EventWindow(self.state)
        self.event_window.hide()
        self.loading_message = LoadingMessage(self.state)
        self.loading_message.hide()
        
        self.action_buttons = []
        self.npc_buttons = []
        
    def update_action_panel(self, buttons):
        for button in self.action_buttons:
            button.kill()
        self.action_buttons.clear()
        
        y = 20
        for item in buttons:
            button = pygame_gui.elements.UIButton(
                relative_rect=pygame.Rect(0, y, 200, 50),
                text=item[0],
                manager=self.ui_manager,
                container=self.left_scrollable,
                command=item[1],
                anchors={"centerx": "centerx"}
            )
            self.action_buttons.append(button)
            
            y += 60
        
        self.left_scrollable.set_scrollable_area_dimensions((250, y + 70))
        
    def update_npc_panel(self, characters):        
        for button in self.npc_buttons:
            button.kill()
        self.npc_buttons.clear()
        
        x = -70
        y = 20
        for character in characters:
            button = pygame_gui.elements.UIButton(
                relative_rect=pygame.Rect(x, y, 120, 120),
                text=character.name,
                manager=self.ui_manager,
                container=self.right_scrollable,
                command=utils.make_callback(self.state.npc_interact, character),
                anchors={"centerx": "centerx"}
            )
            self.npc_buttons.append(button)
            
            x = x * -1
            if x < 0:
                y += 140

        self.right_scrollable.set_scrollable_area_dimensions((300, y + 140))
    
    def open_pause_menu(self):
        self.popup = self.pause_menu
        self.popup.show()
        
    def open_world_map(self):
        self.popup = self.world_map
        self.popup.show()
        
    def open_inventory(self):
        self.inventory.update()
        self.popup = self.inventory
        self.popup.show()
        
    def open_event_window(self):
        self.popup = self.event_window
        self.popup.show()
    
    def open_loading_message(self):
        self.loading_message.show()
        
    def close_loading_message(self):
        self.loading_message.hide()
        
    def close_popup(self):
        self.popup.hide()
    
    def close(self):
        self.pause_menu.close()
        self.world_map.close()
        self.inventory.close()
        self.event_window.close()
        self.loading_message.close()
        self.container.kill()
        
class PauseMenu:
    def __init__(self, state):
        self.state = state
        self.ui_manager = state.ui_manager
        
        self.blocker = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT),
            manager=self.ui_manager,
            starting_height=10,
            object_id=pygame_gui.core.ObjectID(class_id="@transparent_panel")
        )
        self.panel = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(0, 0, 400, 500),
            manager=self.ui_manager,
            container=self.blocker,
            anchors={"center": "center"}
        )

        self.buttons = []
        
        items = [
            ("Resume", self.state.close_popup),
            ("Save Game", self.state.ui_controller.wip_message),
            ("Main Menu", self.state.return_menu)
        ]        
        y = 100
        for item in items:    
            button = pygame_gui.elements.UIButton(
                relative_rect=pygame.Rect(0, y, 250, 50),
                text=item[0],
                manager=self.ui_manager,
                container=self.panel,
                command=item[1],
                anchors={"centerx": "centerx"}
            )
            self.buttons.append(button)
            
            y += 75
    
    def close(self):
        self.blocker.kill()
        
    def hide(self):
        self.blocker.hide()
        
    def show(self):
        self.blocker.show()

class WorldMap:
    def __init__(self, state):
        self.state = state
        self.ui_manager = state.ui_manager
        
        self.blocker = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT),
            manager=self.ui_manager,
            starting_height=10,
            object_id=pygame_gui.core.ObjectID(class_id="@transparent_panel")
        )
        
        self.panel = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(0, 0, 830, 830),
            manager=self.ui_manager,
            container=self.blocker,
            anchors={"center": "center"}
        )
        
        self.world_map = None        
        self.buttons = []
        
    def update(self):
        self.panel.kill()
        
        self.panel = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(0, 0, 830, 830),
            manager=self.ui_manager,
            container=self.blocker,
            anchors={"center": "center"}
        )
    
        self.world_map = pygame_gui.elements.UIImage(
            relative_rect=pygame.Rect(0, 0, 800, 800),
            image_surface=self.state.world_map,
            manager=self.ui_manager,
            container=self.panel,
            anchors={"center": "center"}
        )
        
        self.buttons = []
        
        for place in self.state.landmarks:
            pos = (int(place.position[0] * 0.8) + 10, int(place.position[1] * 0.8) + 10)
            btn = pygame_gui.elements.UIButton(
                relative_rect=pygame.Rect(pos[0], pos[1], 120, 40),
                text=place.name,
                manager=self.ui_manager,
                container=self.panel,
                command=self.state.ui_controller.wip_message
            )
            self.buttons.append(btn)
            
    def close(self):
        self.blocker.kill()
        
    def hide(self):
        self.blocker.hide()
        
    def show(self):
        self.blocker.show()
        
class Inventory:
    def __init__(self, state):
        self.state = state
        self.ui_manager = state.ui_manager
        
        self.blocker = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT),
            manager=self.ui_manager,
            starting_height=10,
            object_id=pygame_gui.core.ObjectID(class_id="@transparent_panel")
        )
        
        self.panel = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(0, 160, 400, 400),
            manager=self.ui_manager,
            container=self.blocker,
            anchors={"centerx": "centerx"}
        )
        
        self.scrollable = pygame_gui.elements.UIScrollingContainer(
            relative_rect=pygame.Rect(0, 0, 400, 400),
            allow_scroll_x=False,
            manager=self.ui_manager,
            container=self.panel
        )
        
        self.widgets = []
        
    def update(self):
        if not self.state.inventory_updated:
            return
        self.state.inventory_updated = False
        
        for widget in self.widgets:
            widget.kill()
        self.widgets.clear()
        
        y = 10
        for k, v in self.state.player.inventory.items():
            item = pygame_gui.elements.UIPanel(
                relative_rect=pygame.Rect(0, y, 380, 30),
                manager=self.ui_manager,
                container=self.scrollable,
                anchors={"centerx": "centerx"},
                object_id=pygame_gui.core.ObjectID(class_id="@transparent_panel")
            )
            name = pygame_gui.elements.UILabel(
                relative_rect=pygame.Rect(0, 0, 300, 30),
                text=self.state.get_item(k).name,
                manager=self.ui_manager,
                container=item,
                anchors={"left": "left"}
            )
            num = pygame_gui.elements.UILabel(
                relative_rect=pygame.Rect(-50, 0, 100, 30),
                text=str(v),
                manager=self.ui_manager,
                container=item,
                anchors={"right": "right"}
            )
            self.widgets.extend([item, name, num])

            y += 30
            
        self.scrollable.set_scrollable_area_dimensions((400, y + 10))
        
    def close(self):
        self.blocker.kill()
        
    def hide(self):
        self.blocker.hide()
        
    def show(self):
        self.blocker.show()
        
class EventWindow:
    def __init__(self, state):
        self.ui_manager = state.ui_manager
        
        self.blocker = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT),
            manager=self.ui_manager,
            starting_height=10,
            object_id=pygame_gui.core.ObjectID(class_id="@transparent_panel")
        )
        
        self.panel = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(0, 180, 600, 400),
            manager=self.ui_manager,
            container=self.blocker,
            anchors={"centerx": "centerx"}
        )
        self.title = pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect(5, 10, 500, 30),
            text="",
            manager=self.ui_manager,
            container=self.panel
        )
        self.text_box = pygame_gui.elements.UITextBox(
            relative_rect=pygame.Rect(5, 15, 330, 350),
            html_text="",
            manager=self.ui_manager,
            container=self.panel,
            anchors={"centery": "centery"}
        )
        self.close = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(-90, -50, 80, 40),
            text="Close",
            manager=self.ui_manager,
            container=self.panel,
            command=self.hide,
            anchors={"right": "right", "bottom": "bottom"}
        )
        
    def setup(self, title="", text=""):
        self.title.set_text(title)
        self.text_box.set_text(text)
        self.show()
    
    def close(self):
        self.blocker.kill()
        
    def hide(self):
        self.blocker.hide()
        
    def show(self):
        self.blocker.show()

class LoadingMessage:
    def __init__(self, state):
        self.ui_manager = state.ui_manager        
        
        self.blocker = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT),
            manager=self.ui_manager,
            starting_height=10,
            object_id=pygame_gui.core.ObjectID(class_id="@transparent_panel")
        )
        
        self.panel = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(0, -60, 250, 100),
            manager=self.ui_manager,
            container=self.blocker,
            anchors={"center": "center"}
        )
        self.label = pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect(0, 0, 150, 30),
            text="Loading...",
            manager=self.ui_manager,
            container=self.panel,
            anchors={"center": "center"}
        )

    def close(self):
        self.blocker.kill()
        
    def hide(self):
        self.blocker.hide()
        
    def show(self):
        self.blocker.show()

class MessageWindow:
    def __init__(self, state, text):
        self.ui_manager = state.ui_manager
        
        width = 300
        height = 200
        x = (SCREEN_WIDTH - width) // 2
        y = (SCREEN_HEIGHT - height) // 2
        
        self.window = pygame_gui.windows.UIMessageWindow(
            rect = (x, y, width, height),
            html_message = text,
            manager = self.ui_manager
        )
