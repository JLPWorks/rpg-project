import random
from dataclasses import dataclass, field
import src.utils as utils

class ActivityManager:
    def __init__(self, state):
        self.state = state
        self._activity = None
        
        self.activities = {}
        
    def load_activities(self):
        data = self.state.data_manager.load_activities()
        for k, v in data.items():
            v.setdefault("id", k)
            self.activities[k] = utils.create_class_from_data(Activity, v)
    
    def start(self, activity):
        self._activity = activity
        getattr(self, activity.type, self.default)()
        
    def default(self):
        pass
    
    def trade(self):
        self.state.ui_controller.wip_message()
        
    def rumor(self):
        self.state.ui_controller.wip_message()
        
    def harvest(self):
        player = self.state.player
        if self._activity.is_crime:
            if random.random() < 0.25:
                self.state.update_text("You nearly got caught by the guards, but you managed to escape...<br>")          
                self.state.time_progress(60)
                return
            else:
                self.state.time_progress(15)
                
        for item in self._activity.items:
            id = item["id"]
            quantity = random.randint(0, item["quantity"]) if item["random"] else item["quantity"]
            if quantity > 0:
                self.state.event_manager.chara_add_item(player, (id, quantity))
                
@dataclass
class Activity:
    id: str = ""
    name: str = ""
    type: str = ""
    is_crime: bool = False
    description: str = ""
    items: dict = field(default_factory=dict)