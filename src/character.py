from dataclasses import dataclass, field
from typing import Optional
import random
from src.data import Place

BASIC_STATS = {
    "health": 500,
    "stamina": 500,
    "mana": 500
}
DEFAULT_ATTRS = {
    "str": 0,
    "dex": 0,
    "con": 0,
    "int": 0,
    "wis": 0,
    "cha": 0
}
DEFAULT_INTERACTIONS = {
    "talk": {"name": "Talk"}
}

class CharacterManager:
    def __init__(self, state):
        self.state = state
        
    def create_character(self, data):
        character = Character.from_data(data)        
        if not character.id:
            character.id = self._make_chara_id()
            
        character.stats.setdefault("basic", BASIC_STATS)
        character.stats.setdefault("attrs", DEFAULT_ATTRS)
        
        location = data.get("location")
        if location in self.state.persistence.places.values():
            character.origin_location = self.state.persistence.places[location]
        
        return character
        
    def _make_chara_id(self):
        id = ""
        idx = 0
        while True:
            id = "chara_" + str(idx)
            if not id in self.state.persistence.characters.keys():
                break
            idx += 1
            
        return id
        
    def load_characters(self):
        chara_data = self.state.data_manager.load_characters()
        schedules = self.state.data_manager.load_schedules()
        
        for k, v in chara_data.items():
            if k in self.state.persistence.characters.keys():
                continue
            v.setdefault("id", k)
            self.state.persistence.characters[k] = self.create_character(v)
            self.state.persistence.characters[k].origin_location = self.state.persistence.places[v["location"]]
            for time, schedule in schedules[v["schedule"]].items():
                self.state.persistence.characters[k].set_schedule(int(time), schedule)
            self.state.persistence.characters[k].interactions.update(DEFAULT_INTERACTIONS)

@dataclass
class Character:
    id: str = ""
    name: str = ""
    is_player: bool = False
    sex: str = ""
    race: str = ""
    appearance: str = ""
    traits: str = ""
    occupation: str = ""
    action: str = ""
    stats: dict = field(default_factory=dict)
    origin_location: Optional["Place"] = None
    current_location: Optional["Place"] = None
    schedules: dict = field(default_factory=dict)
    inventory: dict = field(default_factory=dict)
    interactions: dict = field(default_factory=dict)
        
    @classmethod
    def from_data(cls, data):
        valid = {f.name for f in cls.__dataclass_fields__.values()}
        filtered = {k: v for k, v in data.items() if k in valid}
        return cls(**filtered)

    def set_schedule(self, time, schedule):
        self.schedules[time] = schedule
    
    def get_schedule(self, time):
        t = 0
        for k in self.schedules.keys():
            if time >= k and t <= k:
                t = k
        return self.schedules.get(t, None)
        
class Interaction:
    def __init__(self, state, target):
        self.state = state
        self._player = state.player
        self._target = target
        
    def create_buttons(self):
        buttons = []
        for k, v in self._target.interactions.items():
            id = k
            name = v["name"]
            callback = v.get("callback", None)
            if not callback:
                callback = getattr(self, id, self.default)
            buttons.append((name, callback))
            
        buttons.append(("Leave", self.state.update_action_panel))
        
        return buttons

    def default(self):
        pass

    def talk(self):
        self.state.update_text(f"{self._target.name}: Hello, {self._player.name}. ")
        
        if self._target.occupation == "guard":
            quests = self.state.get_local_quests()
            if quests:
                giver = self.state.get_npc(random.choice(quests).quest_giver)               
                self.state.update_text(f"I heard someone named {giver.name} needs ya help. ")
                if giver.current_location:
                    self.state.update_text(f"Should be in {giver.current_location.name} currently.")
        
        self.state.update_text(f"<br>")