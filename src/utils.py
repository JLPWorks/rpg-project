from datetime import datetime

LOG_FILE = "logs.txt"

def make_callback(callback, *args, **kwargs):
    return lambda: callback(*args, **kwargs)
    
def create_class_from_data(cls, data):
    valid = {f.name for f in cls.__dataclass_fields__.values()}
    filtered = {k: v for k, v in data.items() if k in valid}
    return cls(**filtered)
    
def log(msg):
    lines = []
    lines.append(f"Timestamp: {datetime.now().isoformat()}")
    lines.append(str(msg))
    lines.append("\n")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write("\n".join(lines))
    