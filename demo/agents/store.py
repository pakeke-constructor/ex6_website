import json
import os

PATH = "todo.json"


def load():
    if not os.path.exists(PATH):
        return []
    return json.load(open(PATH))


def save(items):
    json.dump(items, open(PATH, "w"))
