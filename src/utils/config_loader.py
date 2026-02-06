import yaml
import json

def load_yaml(path):
   with open(path) as f:
       return yaml.safe_load(f)

def load_json(path):
   with open(path) as f:
       return json.load(f)