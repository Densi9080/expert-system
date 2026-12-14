import os
import tempfile
from django.conf import settings
import clips


def _rules_path():
    """Ищем bmc.clp в корне проекта, затем в приложении."""
    candidates = [
        os.path.join(settings.BASE_DIR, "bmc.clp"),
        os.path.join(settings.BASE_DIR, "expert_system", "bmc.clp"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    raise FileNotFoundError(
        f"bmc.clp не найден. Проверены пути: {candidates}"
    )


def _load_rules(env):
    """Загружает правила через временный файл в UTF-8 (обход кодировки Windows)."""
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
    """
    Запускает CLIPS с заданными фактами.

    facts: список строк без внешних скобок, например
           ["symptom ping-fails", "context network-unreachable"]

    Возвращает:
        {
            "diagnoses": ["текст диагноза", ...],
            "asks": ["qid", ...],
        }
    """
    env = clips.Environment()
    _load_rules(env)

    for fact in facts:
        try:
            env.assert_string(f"({fact})")
        except clips.CLIPSError:
            # Некорректный факт не должен ронять весь диагностический запрос.
            # В проде здесь стоит логировать, но не падать.
            continue

    env.run()

    diagnoses = []
    asks = []
    for f in env.facts():
        name = f.template.name
        if name == "diagnosis":
            diagnoses.append(str(f[0]))
        elif name == "ask":
            asks.append(str(f[0]))

    return {"diagnoses": diagnoses, "asks": asks}