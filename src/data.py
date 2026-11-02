from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional
import json
import csv
from jinja2 import Environment, FileSystemLoader
import src.utils as utils

DATA_PATH = Path("data/worlds")

class DataManager:
    def __init__(self):
        self._world_id = None
        
    def load_json(self, path):
        with open(path, "r", encoding="utf-8") as f:
            d = json.load(f)
        return d
    
    def load_csv(self, path):
        with open(path, 'r', encoding='utf-8') as f:
            r = csv.DictReader(f)
            out = list(r)
        return out
    
    def load_worlds(self):
        return self.load_json(Path("data/worlds.json"))        
        
    def set_world_id(self, id):
        self._world_id = id
            
    def load_races(self):
        return self.load_json(DATA_PATH.joinpath(self._world_id, "races.json"))
        
    def load_places(self):
        places = {}
        data = self.load_json(DATA_PATH.joinpath(self._world_id, "places.json"))
        
        def apply(d1, d2):
            for k, v in d2.items():
                if isinstance(v, dict) and d1.get(k):
                    apply(d1[k], v)
                else:
                    d1.setdefault(k, v)
        
        def register(d, id, parent=None):
            d.setdefault("id", id)
            place = utils.create_class_from_data(Place, d)
            places[id] = place
            if parent:
                place.parent = parent
                parent.children.append(place)
            if d.get("sections"):
                for k, v in d["sections"].items():
                    child_id = id + "|" + k
                    register(v, child_id, place)
        
        for k, v in data.items():
            if v.get("is_template", False):
                continue
            template = data[v["template"]]
            apply(v, template)
            register(v, k)
            
        return places

    def load_activities(self):
        return self.load_json(DATA_PATH.joinpath(self._world_id, "activities.json"))
            
    def load_characters(self):
        return self.load_json(DATA_PATH.joinpath(self._world_id, "characters.json"))
        
    def load_schedules(self):
        return self.load_json(DATA_PATH.joinpath(self._world_id, "schedules.json"))
        
    def load_quests(self):
        return self.load_json(DATA_PATH.joinpath(self._world_id, "quests.json"))
        
    def load_events(self):
        return self.load_json(DATA_PATH.joinpath(self._world_id, "events.json"))
    
    def load_items(self):
        items = self.load_csv(DATA_PATH.joinpath(self._world_id, "csv/items.csv"))
        data = {item["id"]: utils.create_class_from_data(Item, item) for item in items}
        return data
        
    def load_schema(self, name):
        return self.load_json(Path(f"data/templates/schemas/{name}.json"))
        
    def load_prompt(self, name):
        env = Environment(loader=FileSystemLoader("data/templates/prompts"), trim_blocks=True, lstrip_blocks=True)
        return env.get_template(f"{name}.j2")
        
@dataclass
class Place:
    id: str = ""
    parent: Optional["Place"] = None
    children: list = field(default_factory=list)
    name: str = ""
    description: str = ""
    type: str = ""
    explored: bool = False
    position: tuple = (0, 0)
    connections: list = field(default_factory=list)
    activities: list = field(default_factory=list)
    
    def __post_init__(self):
        if isinstance(self.position, list):
            self.position = tuple(self.position)

@dataclass
class Item:
    id: str = ""
    name: str = ""
    type: str = ""