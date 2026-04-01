import json
import os

CONFIG_FILE = "config.json"


def cargar_config():
    if not os.path.exists(CONFIG_FILE):
        return {"modo": "light"}

    with open(CONFIG_FILE, "r") as f:
        return json.load(f)


def guardar_config(config):
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=4)