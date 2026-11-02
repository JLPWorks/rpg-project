import src.utils as utils
from dataclasses import dataclass, field

class QuestManager:
    def __init__(self, state):
        self.state = state
    
    def load_quests(self):
        data = self.state.data_manager.load_quests()
        for k, v in data.items():
            v.setdefault("id", k)
            self.state.persistence.quests[k] = utils.create_class_from_data(Quest, v)
        self.update_quests()
        
    def update_quests(self):
        for quest in self.state.persistence.quests.values():
            if quest.finished:
                continue
            if quest.prerequisite:
                if not quests[quest.prerequisite].finished:
                    continue
            if not quest.started:
                self.set_quest_giver(quest)
    
    def set_quest_giver(self, quest):
        characters = self.state.persistence.characters
        quest_giver = characters.get(quest.quest_giver)
        if quest_giver:
            quest_giver.interactions[quest.id] = {
                "name": "Quest",
                "callback": utils.make_callback(getattr(self, quest.type, self.default), quest)
            }
        
    def default(self):
        pass
    
    def fetch_quest(self, quest):
        npc = self.state.persistence.characters[quest.quest_giver]
        player = self.state.player
        
        def get_item_str():
            s = ""
            for target in quest.targets:
                id = target["id"]
                quantity = target["quantity"]
                s += f"{self.state.get_item(id).name} x {quantity} "
            return s
        
        def check_progress():
            for target in quest.targets:
                id = target["id"]
                quantity = target["quantity"]
                if player.inventory.get(id, 0) < quantity:
                    return False
            return True
        
        if not quest.started:
            item_str = get_item_str()
            self.state.update_text(f"Quest started: Find {item_str}<br>")
            quest.started = True
            
            targets = [(self.state.get_item(target["id"]), target["quantity"]) for target in quest.targets]
            rewards = [(self.state.get_item(reward["id"]), reward["quantity"]) for reward in quest.rewards]
            self.state.event_manager.update_data({"targets": targets, "rewards": rewards, "npc": npc})
            self.state.event_manager.fetch_quest()
        else:
            if check_progress():
                self.state.update_text(f"{npc.name}: Thank you!<br>")
                
                for target in quest.targets:
                    id = target["id"]
                    quantity = target["quantity"]
                    self.state.event_manager.chara_remove_item(player, (id, quantity))
                    self.state.event_manager.chara_add_item(npc, (id, quantity))
                    
                for reward in quest.rewards:
                    id = reward["id"]
                    quantity = reward["quantity"]
                    self.state.event_manager.chara_add_item(player, (id, quantity))
                    
                quest.finished = True
                npc.interactions.pop(quest.id, None)
                self.update_quests()
                self.state.npc_interact(npc, False)
            
            else:
                self.state.update_text(f"{npc.name}: Have you found {get_item_str()}?<br>")
                
@dataclass
class Quest:
    id: str = ""
    prerequisite: str = ""
    quest_giver: str = ""
    type: str = ""
    repeatable: bool = False
    started: bool = False
    finished: bool = False
    targets: list = field(default_factory=list)
    rewards: list = field(default_factory=list)