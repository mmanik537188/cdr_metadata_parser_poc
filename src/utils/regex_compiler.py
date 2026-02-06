import re

def compile_detection(alias_dict, masking_config):
   compiled_alias = {}
   compiled_patterns = {}
   for pii_type, words in alias_dict.items():
       escaped = [
           w if "[0-9]+" in w else re.escape(w)
           for w in words
       ]
       alias_pattern = r'(^|_)(' + "|".join(escaped) + r')($|_)'
       compiled_alias[pii_type] = re.compile(alias_pattern, re.IGNORECASE)
   # compile value patterns
   for pii_type, cfg in masking_config.items():
       patterns = cfg.get("patterns", [])
       compiled_patterns[pii_type] = [
           re.compile(p, re.IGNORECASE)
           for p in patterns
       ]
   return compiled_alias, compiled_patterns