def generate_alias_dict(pattern_yaml):
   alias_dict = {}
   for field in pattern_yaml.get("pii_fields", []):
       base = field["field_name"].lower()
       words = set([base])
       qualifier = field.get("qualifier_for_abbr")
       if qualifier:
           words.add(base + qualifier.lower())
       overrides = field.get("overrides") or {}
       for _, vals in overrides.items():
           for val in vals:
               words.add(base + val.lower())
       # numeric suffix support
       if field.get("suff_num_range", 0) > 0:
           words.add(f"{base}[0-9]+")
       alias_dict[base] = list(words)
   return alias_dict