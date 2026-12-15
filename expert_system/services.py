import os
import tempfile
from django.conf import settings
from clips import Environment


def _rules_path():
    candidates = [
        os.path.join(settings.BASE_DIR, "bmc.clp"),
        os.path.join(settings.BASE_DIR, "expert_system", "bmc.clp"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    raise FileNotFoundError(f"bmc.clp не найден. Проверены пути: {candidates}")


def _load_rules(env):
    path = _rules_path()
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    with tempfile.NamedTemporaryFile(
        "w", suffix=".clp", delete=False, encoding="utf-8"
    ) as tmp:
        tmp.write(text)
        tmp_path = tmp.name
    try:
        env.load(tmp_path)
    finally:
        os.unlink(tmp_path)


def run_diagnosis(facts):
    env = Environment()  # clipspy
    _load_rules(env)
    for fact in facts:
        try:
            env.assert_string(f"({fact})")
        except Exception:
            continue
    env.run()

    diagnoses = []
    asks = []
    fired = []
    for f in env.facts():
        name = f.template.name
        if name == "diagnosis":
            diagnoses.append(str(f[0]))
        elif name == "ask":
            asks.append(str(f[0]))
        elif name == "fired":
            fired.append({"rule": str(f[0]), "salience": None})

    return {"diagnoses": diagnoses, "asks": asks, "fired_rules": fired}