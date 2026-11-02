import random
from dataclasses import dataclass, field
import src.llm as llm
import src.utils as utils

class EventManager:
    def __init__(self, state):
        self.state = state
        self._event = None
        self._data = {}
        self._resp = None
        self.is_loaded = False
        
        self.events = {}
    
    def load_events(self):
        data = self.state.data_manager.load_events()
        for k, v in data.items():
            v.setdefault("id", k)
            self.events[k] = utils.create_class_from_data(Event, v)
    
    def chara_add_item(self, chara, item):
        k, v = item
        if k in chara.inventory.keys():
            chara.inventory[k] += v
        else:
            chara.inventory[k] = v
        
        if chara == self.state.player:
            self.state.inventory_updated = True
            self.state.update_text(f"Item obtained: {self.state.get_item(k).name} x {v}!<br>")
        
    def chara_remove_item(self, chara, item):
        k, v = item
        n = chara.inventory[k]
        
        chara.inventory[k] -= v
        if chara.inventory[k] <= 0:
            chara.inventory.pop(k, None)
        
        if chara == self.state.player:
            self.state.inventory_updated = True
            self.state.update_text(f"Item removed: {self.state.get_item(k).name} x {min(v, n)}!<br>")
            
    def get_scene_info(self):
        info = {
            "time": self.state.get_time_range(),
            "place": self.state.player.current_location
        }
        info.update(self._data)
        
        return info
    
    def arrival_trigger(self, place):        
        if not place.explored:
            place.explored = True            
            if not place.parent:
                self.check_events("first_arrival")
    
    def wait_trigger(self):        
        if random.random() < 0.25:
            self.check_events("waiting")
    
    def receive_resp(self, resp):
        self._resp = resp
        self.is_loaded = True
        
    def update_data(self, data):
        if data:
            self._data.update(data)
    
    def start_event(self):
        self.update_data(self._resp)
        getattr(self, self._event.type, self.default)()
    
    def check_events(self, trigger):
        events = []
        weights = []
        for event in self.events.values():
            if event.finished or event.trigger != trigger:
                continue
            events.append(event)
            weights.append(event.weight)
            
        self._event = random.choices(events, weights=weights)[0]
        self.start_event()

    def default(self):
        self._event = None
    
    def narration_only(self):
        if self.state.llm_controller.is_working:
            return
        
        if not self._resp:
            self.state.llm_controller.create_request("simple_narration", self._event.prompt)
        else:
            narration = self._data["narration"]
            text = f"<font face=\"consolas\" size=5>{narration}</font>"
            self.state.ui.event_window.setup(self._event.title, text)
            
            if not self._event.repeatable:
                self._event.finished = True
            
            self._event = None
            self._data.clear()
            self._resp = None
            self.is_loaded = False
            
    def find_item(self):
        if self.state.llm_controller.is_working:
            return
            
        if not self._resp:
            items = list(self.state.persistence.items.values())
            item = random.choice(items)
            self._data.update({"item": item, "count": random.randint(1, 5)})
            self.state.llm_controller.create_request("simple_narration", self._event.prompt)
        else:
            narration = self._data["narration"]
            text = f"<font face=\"consolas\" size=5>{narration}</font>"
            self.state.ui.event_window.setup(self._event.title, text)
            
            self.chara_add_item(self.state.player, (self._data["item"].id, self._data["count"]))
            
            if not self._event.repeatable:
                self._event.finished = True
            
            self._event = None
            self._data.clear()
            self._resp = None
            self.is_loaded = False
            
    def lose_item(self):
        if self.state.llm_controller.is_working:
            return
        if len(self.state.player.inventory) < 1:
            return

        if not self._resp:
            items = list(self.state.player.inventory.items())
            id, count = random.choice(items)
            item = self.state.get_item(id)
            count = random.randint(1, count)            
            self._data.update({"item": item, "count": count})
            
            self.state.llm_controller.create_request("simple_narration", self._event.prompt)
        else:
            narration = self._data["narration"]
            text = f"<font face=\"consolas\" size=5>{narration}</font>"
            self.state.ui.event_window.setup(self._event.title, text)
            
            self.chara_remove_item(self.state.player, (self._data["item"].id, self._data["count"]))
            
            if not self._event.repeatable:
                self._event.finished = True
            
            self._event = None
            self._data.clear()
            self._resp = None
            self.is_loaded = False
            
    def fetch_quest(self):
        if self.state.llm_controller.is_working:
            return

        if not self._resp:
            self._event = self.events["fetch_quest"]
            self.state.llm_controller.create_request("simple_narration", self._event.prompt)
        else:
            narration = self._data["narration"]
            text = f"<font face=\"consolas\" size=5>{narration}</font>"
            self.state.ui.event_window.setup(self._event.title, text)
            
            self._event = None
            self._data.clear()
            self._resp = None
            self.is_loaded = False

@dataclass
class Event:
    id: str = ""
    prerequisite: str = ""
    title: str = ""
    type: str = ""
    prompt: str = ""
    trigger: str = ""
    weight: int = 0
    repeatable: bool = False
    finished: bool = False