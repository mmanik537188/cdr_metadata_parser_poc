from pathlib import Path
import xml.etree.ElementTree as ET
from utils.config_loader import load_yaml, load_json
from utils.alias_generator import generate_alias_dict
from utils.regex_compiler import compile_detection

###################################
# LOAD CONFIG
###################################
BASE_DIR = Path(__file__).resolve().parents[1]
pattern_yaml = load_yaml(BASE_DIR / "config/pattern_config.yaml")
masking_config = load_json(BASE_DIR / "config/masking_config.json")
run_config = load_json(BASE_DIR / "config/run_config.json")
alias_dict = generate_alias_dict(pattern_yaml)
compiled_alias, compiled_patterns = compile_detection(
   alias_dict,
   masking_config
)

###################################
# NORMALIZE TAG
###################################
def normalize(tag):
   if "}" in tag:
       tag = tag.split("}", 1)[1]
   return tag.lower().strip()

###################################
# MASK USING CONFIG
###################################
def mask_value(pii_type, value):
   cfg = masking_config.get(pii_type)
   if not cfg:
       return value
   if cfg.get("use_default"):
       return cfg.get("default_value", "MASKED")
   else:
       print(f"[NOT MASKED - FLAG FALSE] {pii_type}: {value}")
       return value

###################################
# DETECT TAG
###################################
def detect_tag(tag, value):
   for pii_type, pattern in compiled_alias.items():
       if pattern.search(tag):
           return mask_value(pii_type, value)
   return value

###################################
# DETECT VALUE (VERY IMPORTANT)
###################################
def detect_value(text):
   for pii_type, patterns in compiled_patterns.items():
       for pattern in patterns:
           if pattern.search(text):
               cfg = masking_config.get(pii_type)
               if cfg.get("use_default"):
                   replacement = cfg.get("default_value")
                   text = pattern.sub(replacement, text)
               else:
                   print(f"[PATTERN FOUND - NOT MASKED] {pii_type}: {text}")
   return text

###################################
# PROCESS XML
###################################
def process_xml(input_file, output_file):
   tree = ET.parse(input_file)
   root = tree.getroot()
   masked_count = 0
   for elem in root.iter():
       if elem.text and elem.text.strip():
           original = elem.text
           # Tag detection
           elem.text = detect_tag(normalize(elem.tag), elem.text)
           # Value detection
           elem.text = detect_value(elem.text)
           if elem.text != original:
               masked_count += 1
   tree.write(output_file, encoding="utf-8", xml_declaration=True)
   print(f"✅ Masked {masked_count} fields → {input_file.name}")

###################################
# RUNNER
###################################
def run():
   run_type = run_config.get("run_type")
   input_dir = BASE_DIR / f"data/input/{run_type}"
   output_dir = BASE_DIR / "data/output"
   output_dir.mkdir(exist_ok=True)
   print(f"\n🚀 Running pipeline for: {run_type.upper()}\n")
   for file in input_dir.glob("*.xml"):
       output_file = output_dir / file.name
       process_xml(file, output_file)

if __name__ == "__main__":
   run()