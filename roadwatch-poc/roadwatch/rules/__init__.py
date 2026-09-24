from .black_smoke import BlackSmokeRule
from .crosswalk import CrosswalkRule
from .missing_plate import MissingPlateRule

RULES = {rule.name: rule for rule in (MissingPlateRule, BlackSmokeRule, CrosswalkRule)}

__all__ = ["RULES", "BlackSmokeRule", "CrosswalkRule", "MissingPlateRule"]
