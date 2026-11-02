import pygame, pygame_gui
import random
import config
from src.ui import UIController
from src.data import DataManager
from src.event import EventManager
from src.activity import ActivityManager
from src.character import CharacterManager, Interaction
from src.quest import QuestManager
from src.llm import LLMController
import src.utils as utils

SCREEN_WIDTH = config.SCREEN_WIDTH
SCREEN_HEIGHT = config.SCREEN_HEIGHT

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.ui_manager = pygame_gui.UIManager((SCREEN_WIDTH, SCREEN_HEIGHT), "theme.json")
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.state_manager = StateManager(self.ui_manager, self.screen)
        
    def run(self):
        while self.running:
            dt = self.clock.tick(60) / 1000
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                self.ui_manager.process_events(event)
                self.state_manager.current_state.handle_event(event)
            
            if self.state_manager.if_quit_game:
                self.running = False
                continue            
            
            try:
                self.state_manager.current_state.update(dt)            
                self.screen.fill((30, 30, 30))
                self.state_manager.current_state.draw(self.screen)
                
                self.ui_manager.update(dt)
                self.ui_manager.draw_ui(self.screen)
                
                self.state_manager.current_state.draw_overlay(self.screen)
    
                pygame.display.update()
            
            except Exception as e:
                utils.log(e)
                print("An error occurred. Check the logs for details.")
            
class StateManager:
    def __init__(self, ui_manager, screen):
        self.ui_manager = ui_manager
        self.screen = screen
        self.current_state = None
        
        self.change_state(MainMenuState) 
        self.if_quit_game = False
        self.new_game_settings = None
    
    def change_state(self, state_cls):
        if self.current_state:
            self.current_state.exit()
        self.current_state = state_cls(self.ui_manager, self.screen)
        self.current_state.state_manager = self
        self.current_state.enter()
        
class GameState:
    def __init__(self, ui_manager, screen):
        self.ui_manager = ui_manager
        self.screen = screen
        
    def enter(self):
        pass

    def exit(self):
        self.ui_controller.close_ui()

    def handle_event(self, event):
        pass

    def update(self, dt):
        pass

    def draw(self, surface):
        pass
        
    def draw_overlay(self, surface):
        pass
        
class MainMenuState(GameState):
    def enter(self):
        self.ui_controller = UIController(self)
        self.ui_controller.main_menu_ui()

    def new_game(self):
        self.state_manager.change_state(NewGameState)
        
    def quit_game(self):
        self.state_manager.if_quit_game = True

class OverlayState(GameState):
    def enter(self):
        self.ui_controller = UIController(self)
        self._setup()
        self.allow_popup = True
        self.if_pause = False
    
    def _setup(self):
        pass
        
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if self.if_pause:
                self.close_popup()                
            elif self.allow_popup:
                self.pause_menu()
                
    def pause_menu(self):
        self.ui.open_pause_menu()
        self.if_pause = True
    
    def close_popup(self):
        self.ui.close_popup()
        self.if_pause = False
            
    def return_menu(self):
        self.state_manager.change_state(MainMenuState)

class NewGameState(OverlayState):
    def _setup(self):
        self.data_manager = DataManager()
        
        self.worlds = self.data_manager.load_worlds()
        self.world_ids = [id for id in self.worlds.keys()]
        self.races = None
        
        self.ui_controller.new_game_ui()
        self.ui = self.ui_controller.ui
        
        self.inputs = {
            "name": "",
            "race": "",
            "sex": "",
            "appearance": "",
            "traits": "",
            "world": "",
        }
        
        world_options = [(value["name"], key) for key, value in self.worlds.items()]
        self.ui.inputs["world"].add_options(world_options)
        
        self.free_points = 20
        self.base_attrs = None
        self.adjustment = {
            "str": 0,
            "dex": 0,
            "con": 0,
            "int": 0,
            "wis": 0,
            "cha": 0,
        }
        self.set_base_attrs()
    
    def handle_event(self, event):
        super().handle_event(event)
        if event.type == pygame_gui.UI_TEXT_ENTRY_CHANGED:
            if event.ui_element == self.ui.inputs["name"]:
                self.inputs["name"] = event.text
            elif event.ui_element == self.ui.inputs["appearance"]:
                self.inputs["appearance"] = event.text
            elif event.ui_element == self.ui.inputs["traits"]:
                self.inputs["traits"] = event.text
        elif event.type == pygame_gui.UI_DROP_DOWN_MENU_CHANGED:
            if event.ui_element == self.ui.inputs["race"]:
                self.inputs["race"] = event.selected_option_id
                self.set_base_attrs()                
            elif event.ui_element == self.ui.inputs["sex"]:
                self.inputs["sex"] = event.selected_option_id
            elif event.ui_element == self.ui.inputs["world"]:
                self.inputs["world"] = event.selected_option_id
                self.inputs["race"] = ""
                self.set_race_options(event.selected_option_id)
    
    def set_race_options(self, world_id):
        self.ui.clear_race_options()       
        self.set_base_attrs()
        
        if not world_id in self.world_ids:
            return
        self.data_manager.set_world_id(world_id)
        self.races = self.data_manager.load_races()
        options = [(self.races[key]["name"], key) 
                    for key in self.worlds[world_id]["playable_races"]]
        self.ui.inputs["race"].add_options(options)
    
    def set_base_attrs(self):
        if self.inputs["race"]:
            self.base_attrs = self.races[self.inputs["race"]]["base_attrs"]
        else:
            self.base_attrs = {
                "str": 0,
                "dex": 0,
                "con": 0,
                "int": 0,
                "wis": 0,
                "cha": 0,
            }
        self.set_attr_display()

    def set_attr_display(self):
        for key in self.base_attrs.keys():
            self.ui.stats[key].set_text(str(self.base_attrs[key] + self.adjustment[key]))
    
    def increase_attr(self, key):
        if self.free_points > 0:
            self.adjustment[key] += 1
            self.free_points -= 1
            self.set_attr_display()
            
    def decrease_attr(self, key):
        if self.adjustment[key] > 0:
            self.adjustment[key] -= 1
            self.free_points += 1
            self.set_attr_display()
            
    def start_new_game(self):
        for value in self.inputs.values():
            if not value:
                self.ui_controller.create_message("PLAYER INFO INCOMPLETE!")
                return
        
        attrs = {key: self.base_attrs[key] + self.adjustment[key] for key in self.base_attrs.keys()}
        self.inputs["stats"] = {}
        self.inputs["stats"]["attrs"] = attrs
        self.inputs["is_player"] = True
            
        self.state_manager.new_game_settings = self.inputs
        self.state_manager.change_state(GameplayState)
        
class GameplayState(OverlayState):
    def _setup(self):
        self.persistence = Persistence()
        
        self.data_manager = DataManager()
        self.event_manager = EventManager(self)
        self.activity_manager = ActivityManager(self)
        self.character_manager = CharacterManager(self)
        self.quest_manager = QuestManager(self)
        self.llm_controller = LLMController(self)
        
        self.inventory_updated = False
        
        self.ui_controller.gameplay_ui()
        self.ui = self.ui_controller.ui
        
        self._text = ""
        self._interaction = None
        
        self.text_input = ""
        
        self.player = None
        if self.state_manager.new_game_settings:
            self._world_init()
            
        self.update_characters()
        
        self.update_action_panel()
        self.update_npc_panel()
        
        self.world_map = None
        self.paths = set()
        self.landmarks = None
        self._create_world_map()

    def handle_event(self, event):
        super().handle_event(event)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_m:    
            if self.allow_popup:
                self.ui.open_world_map()
                
        if event.type == pygame.KEYDOWN and event.key == pygame.K_i:    
            if self.allow_popup:
                self.ui.open_inventory()

    def update(self, dt):
        if self.ui.text_input.is_focused:
            self.allow_popup = False        
        else:
            self.allow_popup = True
            
        if self.llm_controller.is_working:            
            self.allow_popup = False
            self.ui.open_loading_message()
        else:
            self.ui.close_loading_message()
        
        if self.event_manager.is_loaded:
            self.event_manager.start_event()
        
    def _world_init(self):
        settings = self.state_manager.new_game_settings
        
        world_id = settings["world"]        
        self.data_manager.set_world_id(world_id)
        
        self.persistence.world_id = world_id
        self.persistence.races = self.data_manager.load_races()
        self.persistence.places = self.data_manager.load_places()
        self.persistence.items = self.data_manager.load_items()
        self.persistence.time = 720
        
        self.event_manager.load_events()
        self.activity_manager.load_activities()
        self.character_manager.load_characters()
        self.quest_manager.load_quests()
        
        self.persistence.player = self.character_manager.create_character(settings)
        self.player = self.persistence.player
        self.player.current_location = next(iter(self.persistence.places.values()))
        self.event_manager.arrival_trigger(self.player.current_location)
        
        self.set_time_display()

    def _create_world_map(self):
        self.world_map = pygame.Surface((1000, 1000))
        self.world_map.set_colorkey((0, 0, 0))
        self.world_map.fill((0, 0, 0))
        
        for place in self.persistence.places.values():
            pos1 = place.id
            for id in place.connections:
                pos2 = self.persistence.places[id].id
                self.paths.add(tuple(sorted((pos1, pos2))))                
        for path in self.paths:
            start = self.persistence.places[path[0]].position
            end = self.persistence.places[path[1]].position
            pygame.draw.line(self.world_map, (255, 255, 255), start, end, 3)
        self.landmarks = [place for place in self.persistence.places.values() if not place.parent]
        for place in self.landmarks:
            pygame.draw.circle(self.world_map, (255, 255, 255), place.position, 5)
        pygame.draw.circle(self.world_map, (255, 0, 0), self.player.current_location.position, 5)
        
        self.ui.world_map.update()
            
    def open_world_map(self):
        self.ui.open_world_map()
        self.if_pause = True
        
    def open_inventory(self):
        self.ui.open_inventory()
        self.if_pause = True

    def update_action_panel(self):              
        buttons = []
        for id in self.player.current_location.activities:
            activity = self.activity_manager.activities[id]
            callback = utils.make_callback(self.activity_manager.start, activity)
            buttons.append((activity.name, callback))
        
        buttons.extend([("Wait", self._wait_button), ("Go to...", self._goto_button)])
        
        parent = self.player.current_location.parent
        if parent:
            name = "Return to " + parent.name
            callback = utils.make_callback(self._goto, parent)
            buttons.append((name, callback))
        
        self.ui.update_action_panel(buttons)
        
    def update_npc_panel(self):
        characters = []
        for character in self.persistence.characters.values():
            if character.current_location == self.player.current_location and not character.is_player:
                characters.append(character)
        self.ui.update_npc_panel(characters)

    def _wait_button(self):
        self.time_progress(60)
        self.update_text(f"You waited for 1 hour at {self.player.current_location.name}...<br>")
        self.event_manager.wait_trigger()        
    
    def _goto_button(self):
        buttons = []
        
        for place in self.player.current_location.children:
            name = place.name
            callback = utils.make_callback(self._goto, place)
            buttons.append((name, callback))
        
        buttons.append(("Back", self.update_action_panel))
        self.ui.update_action_panel(buttons)

    def _goto(self, place):
        self.player.current_location = place
        self.update_action_panel()
        self.time_progress(15)        
        self.update_text(f"You arrived at {place.name}...<br>")
        self.event_manager.arrival_trigger(place)
        
    def get_time_info(self):
        day = self.persistence.time // 1440
        hour = self.persistence.time % 1440 // 60
        minute = self.persistence.time % 1440 % 60
        
        return (day, hour, minute)
        
    def get_time_range(self):
        h = self.get_time_info()[1]        
        ranges = [
            ("DEEP NIGHT", range(0, 3)),
            ("PREDAWN", range(3, 6)),
            ("MORNING", range(6, 12)),
            ("AFTERNOON", range(12, 18)),
            ("EVENING", range(18, 21)),
            ("NIGHT", range(21, 24))
        ]
        for r in ranges:
            if h in r[1]:
                return r[0]
        
    def set_time_display(self):
        time = self.get_time_info()
        self.ui.time_label.set_text(f"DAY{time[0]} {time[1]:02}:{time[2]:02}")
    
    def _day_start(self):
        pass
        
    def _day_end(self):
        pass
    
    def time_progress(self, time):
        if self.get_current_time() + time >= 1440:
            self._day_end()
            self._day_start()
        
        self.persistence.time += time
        self.update_characters()
        self.update_npc_panel()

        self.set_time_display()
        
    def get_current_time(self):
        return self.persistence.time % 1440
        
    def search_place_ids(self, place, key):
        lst = []
        def search(places, key):
            for pl in places:
                if pl.id.split("|")[-1] == key:
                    lst.append(pl.id)
                search(pl.children, key)
        search(place.children, key)
        if not lst and key:
            lst.append(place.id)
        return lst
    
    def update_characters(self):
        for character in self.persistence.characters.values():
            if character.is_player:
                continue
            time = self.get_current_time()
            schedule = character.get_schedule(time)
            if schedule:
                key = schedule["location"]
                ids = self.search_place_ids(character.origin_location, key)
                id = random.choice(ids) if ids else ""
                location = self.get_place(id)
                action = schedule["action"]
                
                character.current_location = location
                character.action = action
                
    def update_text(self, text, if_clear=False):
        if if_clear:
            self._text = ""
        self._text += text
        self._text = self._text[-500:]
        self.ui.text_box.set_text(f"<font face=\"consolas\" size=5.5>{self._text}</font>")
        
        w = SCREEN_WIDTH // 4 + 10
        h = -SCREEN_HEIGHT // 4 - 50
        if self.ui.text_box.scroll_bar is not None:
            self.ui.text_box.scroll_bar.set_relative_position((w, h))
            self.ui.text_box.scroll_bar.set_scroll_from_start_percentage(1.0)
    
    def npc_interact(self, npc, has_msg=True):
        self._interaction = Interaction(self, npc)
        buttons = self._interaction.create_buttons()
            
        self.ui.update_action_panel(buttons)
        if has_msg:
            self.update_text(f"You approached {npc.name}...<br>")
    
    def get_item(self, id):
        return self.persistence.items.get(id)
        
    def get_place(self, id):
        return self.persistence.places.get(id)
        
    def get_npc(self, id):
        return self.persistence.characters.get(id)
        
    def get_local_quests(self):
        quests = []
        for quest in self.persistence.quests.values():
            if quest.started or quest.finished:
                continue
            giver = self.get_npc(quest.quest_giver)
            if not giver:
                continue
            if giver.origin_location == self.player.current_location:
                quests.append(quest)
        return quests
        
class Persistence:
    def __init__(self):
        self.world_id = None
        self.places = None
        self.races = None
        self.characters = {}
        self.quests = {}
        self.time = 0
        self.player = None
        self.items = None