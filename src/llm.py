import jinja2
import json
import requests
import threading
import config
import src.utils as utils

class LLMController:
    def __init__(self, state):
        self.state = state
        self._request = None
        self._respond = None
        
        self.is_working = False
        
    def create_request(self, schema, prompt):
        scene_info = self.state.event_manager.get_scene_info()
        data = {
            "url": config.LLM_URL,
            "model": config.LLM_MODEL,
            "options": config.LLM_OPTIONS,
            "schema": self.state.data_manager.load_schema(schema),
            "prompt": self.state.data_manager.load_prompt(prompt).render(**scene_info)
        }        
        self._request = Request.create(data)
        
        self.is_working = True
        thread = threading.Thread(target=self._get_resp)
        thread.daemon = True
        thread.start()
        
    def _get_resp(self):
        self._request.send()
        if self._request.has_error:
            self.state.ui_controller.raise_error()
        else:
            data = self._request.respond.json()
            resp = None
            try:
                resp = json.loads(data["message"]["content"])
            except Exception as e:
                utils.log(e)
                self.state.ui_controller.raise_error()
            
            if resp:
                self.state.event_manager.receive_resp(resp)
        
        self.is_working = False
        
class Request:
    def __init__(self):
        self.url = None
        self.model = None
        self.options = None
        self.schema = None
        self.prompt = None
        
        self.respond = None
        self.has_error = False
        
    @classmethod
    def create(cls, data):
        obj = cls()
        for k, v in data.items():
            if hasattr(obj, k):
                setattr(obj, k, v)
        
        return obj
        
    def send(self):
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": self.prompt}],
            "think": False,
            "format": self.schema,
            "options": self.options,
            "stream": False,
        }
        
        utils.log(payload)
        
        try:
            self.respond = requests.post(self.url, json=payload, timeout=120)
        except Exception as e:            
            self.has_error = True
            utils.log(e)
        
        if self.respond:
            if self.respond.status_code >= 400:
                self.has_error = True
            utils.log(self.respond.text)
