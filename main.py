import json
import os
import tempfile
from pathlib import Path
from typing import Optional

import clips
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates


# ============================================================
# НАСТРОЙКИ ПРИЛОЖЕНИЯ
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
RULES_PATH = BASE_DIR / "bmc.clp"
TEMPLATES_DIR = BASE_DIR / "templates"

app = FastAPI(title="BMC Expert System")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


# ============================================================
# ПЕРВИЧНЫЕ ВОПРОСЫ
#
# Ответ "Да"  -> (symptom ...)
# Ответ "Нет" -> (not-symptom ...)
# ============================================================

PRIMARY_QUESTIONS = [
    "ping-fails",
    "ping-succeeds",
    "host-os-running",
    "ipmi-auth-failed",
    "ipmi-connection-timeout",
    "web-ui-inaccessible",
    "kvm-open-failed",
    "certificate-error",
    "power-control-failed",
    "sensor-alert",
    "redfish-400",
    "redfish-403",
    "ipmi-session-timeout",
    "ipmi-bmc-busy",
    "kvm-black-screen",
    "kvm-keyboard-mouse-dead",
    "host-os-down",
]


# ============================================================
# УТОЧНЯЮЩИЕ ВОПРОСЫ
#
# Ответ "Да"  -> (context ...)
# Ответ "Нет" -> (not-symptom ...)
# ============================================================

CONTEXT_QUESTIONS = [
    "certificate-expired",
    "certificate-untrusted",
    "wrong-username",
    "wrong-password",
    "insufficient-privilege",
    "kvm-port-blocked",
    "too-many-sessions",
    "dgpu-installed",
    "redfish-type-error",
    "wrong-kg-key",
    "cipher-suite-mismatch",
    "account-locked",
    "ldap-config-error",
    "ipmi-2.0-disabled",
    "bmc-ip-conflict",
    "tls-version-mismatch",
    "java-version-unsupported",
    "browser-cache-corrupt",
    "resolution-out-of-range",
    "firmware-bug",
    "usb-emulation-hang",
    "sensor-hardware-fault",
    "raid-controller-error",
    "backplane-comm-error",
    "pxe-mac-mismatch",
]


# ============================================================
# ТЕКСТЫ ВОПРОСОВ
# ============================================================

QUESTION_TEXT = {
    # Первичные вопросы
    "ping-fails": "Не проходит ping до BMC?",
    "ping-succeeds": "Ping до BMC проходит успешно?",
    "host-os-running": "Хостовая операционная система работает?",
    "ipmi-auth-failed": "Возникает ошибка аутентификации IPMI?",
    "ipmi-connection-timeout": "Возникает тайм-аут подключения по IPMI?",
    "web-ui-inaccessible": "Недоступен веб-интерфейс BMC?",
    "kvm-open-failed": "Не удаётся открыть KVM-консоль?",
    "certificate-error": "Появляется ошибка сертификата?",
    "power-control-failed": "Управление питанием через BMC не работает?",
    "sensor-alert": "Есть предупреждения датчиков (sensor alert)?",
    "redfish-400": "Redfish возвращает ошибку HTTP 400?",
    "redfish-403": "Redfish возвращает ошибку HTTP 403?",
    "ipmi-session-timeout": "Возникает тайм-аут сессии IPMI?",
    "ipmi-bmc-busy": "BMC сообщает о занятости (busy)?",
    "kvm-black-screen": "KVM открывается, но экран чёрный?",
    "kvm-keyboard-mouse-dead": "В KVM не работают клавиатура и мышь?",
    "host-os-down": "Хостовая операционная система не работает?",

    # Уточнения IPMI
    "wrong-username": "Возможно, указано неверное имя пользователя IPMI?",
    "wrong-password": "Возможно, указан неверный пароль IPMI?",
    "insufficient-privilege": "У пользователя недостаточно привилегий?",
    "wrong-kg-key": "Ключ K_g совпадает на BMC и клиенте?",
    "cipher-suite-mismatch": "Набор шифров IPMI 2.0 поддерживается BMC?",
    "ipmi-2.0-disabled": "IPMI 2.0 отключён на BMC?",
    "account-locked": "Учётная запись заблокирована?",
    "ldap-config-error": "Используется LDAP/AD и есть ошибки конфигурации?",

    # Уточнения сети
    "bmc-ip-conflict": "Возможен конфликт IP-адресов BMC?",

    # Уточнения WebUI и TLS
    "certificate-expired": "Сертификат BMC истёк?",
    "certificate-untrusted": "Сертификат BMC не является доверенным?",
    "tls-version-mismatch": "Возможно несовпадение версии TLS?",

    # Уточнения KVM
    "kvm-port-blocked": "Порт KVM (2198/5900) заблокирован firewall?",
    "too-many-sessions": "Открыто слишком много сессий KVM?",
    "java-version-unsupported": "Версия Java несовместима с KVM?",
    "browser-cache-corrupt": "Кэш браузера или Java мог повредиться?",
    "resolution-out-of-range": "Разрешение ОС выше 1280x1024?",
    "usb-emulation-hang": "Эмуляция USB могла зависнуть?",
    "dgpu-installed": "Установлена дискретная GPU (dGPU)?",
    "firmware-bug": "Возможна ошибка прошивки BMC, влияющая на KVM?",

    # Уточнения Redfish и PXE
    "redfish-type-error": "В запросе Redfish указан неверный тип данных?",
    "pxe-mac-mismatch": "MAC-адрес PXE не совпадает с ожидаемым?",

    # Уточнения датчиков
    "sensor-hardware-fault": "Датчик указывает на аппаратную неисправность?",
    "raid-controller-error": "Есть ошибка RAID-контроллера?",
    "backplane-comm-error": "Есть ошибка связи с backplane?",
}


# ============================================================
# ПРИОРИТЕТЫ ВОПРОСОВ
#
# Сначала базовая проверка доступности.
# Затем — уточнения по уже выявленным проблемам.
# После этого — остальные первичные вопросы.
#
# Это порядок отображения в интерфейсе.
# Он не изменяет правила CLIPS.
# ============================================================

INITIAL_QUESTIONS = [
    "ping-fails",
    "ping-succeeds",
    "host-os-running",
]

REMAINING_PRIMARY_QUESTIONS = [
    qid for qid in PRIMARY_QUESTIONS
    if qid not in INITIAL_QUESTIONS
]

QUESTION_ORDER = (
    INITIAL_QUESTIONS
    + CONTEXT_QUESTIONS
    + REMAINING_PRIMARY_QUESTIONS
)

QUESTION_PRIORITY = {
    qid: index
    for index, qid in enumerate(QUESTION_ORDER)
}


# ============================================================
# ПРОВЕРКА ИДЕНТИФИКАТОРОВ
# ============================================================

ALL_QUESTION_IDS = set(PRIMARY_QUESTIONS + CONTEXT_QUESTIONS)

QUESTION_KIND = {
    qid: "symptom"
    for qid in PRIMARY_QUESTIONS
}

QUESTION_KIND.update({
    qid: "context"
    for qid in CONTEXT_QUESTIONS
})


# ============================================================
# ЗАГРУЗКА ПРАВИЛ CLIPS
# ============================================================

def load_rules(env: clips.Environment) -> None:
    """
    Загружает bmc.clp в переданное окружение CLIPS.

    Временный UTF-8 файл используется для корректной загрузки
    правил, в том числе содержащих русский текст.
    """

    if not RULES_PATH.exists():
        raise FileNotFoundError(
            f"Файл правил не найден: {RULES_PATH}"
        )

    with open(RULES_PATH, "r", encoding="utf-8") as source:
        rules_text = source.read()

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".clp",
            encoding="utf-8",
            delete=False,
        ) as temp_file:
            temp_file.write(rules_text)
            temp_path = temp_file.name

        env.load(temp_path)

    finally:
        if temp_path and os.path.exists(temp_path):
            os.unlink(temp_path)


# ============================================================
# ПРОВЕРКА СОХРАНЁННЫХ ФАКТОВ
# ============================================================

def normalize_known_facts(raw_facts) -> list[str]:
    """
    Проверяет факты, пришедшие из HTML-формы.

    Разрешённые форматы:
        symptom question-id
        not-symptom question-id
        context question-id

    Неизвестные факты и противоречивые ответы отклоняются.
    """

    if not isinstance(raw_facts, list):
        raise HTTPException(
            status_code=400,
            detail="Некорректный формат сохранённых фактов.",
        )

    result = []
    answers_by_question = {}

    for item in raw_facts:
        if not isinstance(item, str):
            continue

        parts = item.strip().split()

        if len(parts) != 2:
            continue

        fact_type, qid = parts

        if qid not in ALL_QUESTION_IDS:
            continue

        if fact_type not in ("symptom", "not-symptom", "context"):
            continue

        # Для уточняющего вопроса положительный ответ
        # должен сохраняться именно как context.
        if fact_type == "context" and QUESTION_KIND[qid] != "context":
            continue

        # Для первичного вопроса положительный ответ
        # должен сохраняться как symptom.
        if fact_type == "symptom" and QUESTION_KIND[qid] != "symptom":
            continue

        previous = answers_by_question.get(qid)

        if previous is not None and previous != fact_type:
            raise HTTPException(
                status_code=400,
                detail=f"Обнаружены противоречивые ответы на вопрос {qid}.",
            )

        if previous is None:
            answers_by_question[qid] = fact_type
            result.append(f"{fact_type} {qid}")

    return result


def get_answered_question_ids(known_facts: list[str]) -> set[str]:
    """Возвращает ID вопросов, на которые уже получен ответ."""

    answered = set()

    for fact in known_facts:
        parts = fact.split()

        if len(parts) == 2:
            fact_type, qid = parts

            if fact_type in ("symptom", "not-symptom", "context"):
                answered.add(qid)

    return answered


# ============================================================
# СОЗДАНИЕ ОКРУЖЕНИЯ CLIPS
# ============================================================

def create_environment(known_facts: list[str]) -> clips.Environment:
    """
    Создаёт новое окружение CLIPS, загружает правила,
    восстанавливает ранее полученные ответы и запускает вывод.
    """

    env = clips.Environment()
    load_rules(env)

    for fact in known_facts:
        env.assert_string(f"({fact})")

    env.run()

    return env


# ============================================================
# ПОЛУЧЕНИЕ ВОПРОСОВ И ДИАГНОЗОВ
# ============================================================

def collect_asks(env: clips.Environment) -> list[str]:
    """Получает все активные вопросы из CLIPS."""

    asks = []

    for fact in env.facts():
        if fact.template.name == "ask":
            qid = str(fact[0])

            if qid in ALL_QUESTION_IDS and qid not in asks:
                asks.append(qid)

    return asks


def collect_diagnoses(env: clips.Environment) -> list[str]:
    """Получает диагнозы, сформированные CLIPS."""

    diagnoses = []

    for fact in env.facts():
        if fact.template.name == "diagnosis":
            diagnoses.append(str(fact[0]))

    return diagnoses


def select_next_question(
    asks: list[str],
    known_facts: list[str],
) -> Optional[str]:
    """
    Выбирает следующий вопрос.

    Приоритет:
    1. Вопросы первичной проверки доступности.
    2. Уточнения по уже выявленным симптомам.
    3. Остальные первичные вопросы.

    Уже отвеченные вопросы повторно не показываются.
    """

    answered = get_answered_question_ids(known_facts)

    available = [
        qid for qid in asks
        if qid not in answered
    ]

    if not available:
        return None

    return min(
        available,
        key=lambda qid: QUESTION_PRIORITY.get(qid, 10000),
    )


# ============================================================
# ОБРАБОТКА ОТВЕТА ПОЛЬЗОВАТЕЛЯ
# ============================================================

def make_answer_fact(qid: str, answer: str) -> str:
    """
    Преобразует ответ пользователя в факт CLIPS.

    Первичный вопрос:
        Да  -> symptom
        Нет -> not-symptom

    Уточняющий вопрос:
        Да  -> context
        Нет -> not-symptom
    """

    if qid not in ALL_QUESTION_IDS:
        raise HTTPException(
            status_code=400,
            detail="Неизвестный идентификатор вопроса.",
        )

    if answer not in ("yes", "no"):
        raise HTTPException(
            status_code=400,
            detail="Ответ должен быть yes или no.",
        )

    if answer == "no":
        return f"not-symptom {qid}"

    if QUESTION_KIND[qid] == "context":
        return f"context {qid}"

    return f"symptom {qid}"


def retract_ask_fact(env: clips.Environment, qid: str) -> None:
    """
    Удаляет из окружения уже отвеченный факт ask.

    Это не позволяет старому вопросу оставаться
    среди активных вопросов после ответа.
    """

    for fact in list(env.facts()):
        if (
            fact.template.name == "ask"
            and str(fact[0]) == qid
        ):
            fact.retract()


# ============================================================
# ОТОБРАЖЕНИЕ СТРАНИЦ
# ============================================================

def render_question(
    request: Request,
    qid: str,
    known_facts: list[str],
    first_page: bool = False,
):
    """Отображает страницу с вопросом."""

    template_name = "index.html" if first_page else "question.html"

    return templates.TemplateResponse(
        request,
        template_name,
        {
            "question": (
                qid,
                QUESTION_TEXT.get(qid, qid),
            ),
            "qid": qid,
            "facts": json.dumps(
                known_facts,
                ensure_ascii=False,
            ),
        },
    )


def render_result(
    request: Request,
    diagnoses: list[str],
    known_facts: list[str],
):
    """Отображает страницу с результатом диагностики."""

    return templates.TemplateResponse(
        request,
        "result.html",
        {
            "diagnoses": diagnoses,
            "facts": json.dumps(
                known_facts,
                ensure_ascii=False,
            ),
        },
    )


# ============================================================
# ГЛАВНАЯ СТРАНИЦА
# ============================================================

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """
    Начинает новую диагностику.
    """

    known_facts = []

    try:
        env = create_environment(known_facts)

        diagnoses = collect_diagnoses(env)

        if diagnoses:
            return render_result(
                request,
                diagnoses,
                known_facts,
            )

        asks = collect_asks(env)

        qid = select_next_question(
            asks,
            known_facts,
        )

        if qid is None:
            return render_result(
                request,
                ["Экспертная система не сформировала вопросов для диагностики."],
                known_facts,
            )

        return render_question(
            request,
            qid,
            known_facts,
            first_page=True,
        )

    except Exception as error:
        return render_result(
            request,
            [f"Ошибка запуска экспертной системы: {error}"],
            known_facts,
        )


# ============================================================
# ОСНОВНОЙ МАРШРУТ ДИАГНОСТИКИ
# ============================================================

@app.post("/diagnose", response_class=HTMLResponse)
async def diagnose(
    request: Request,
    facts: str = Form("[]"),
    answer: str = Form(""),
    qid: str = Form(""),
):
    """
    Принимает ответ пользователя, восстанавливает окружение CLIPS,
    добавляет новый факт и получает следующий вопрос или диагноз.
    """

    # --------------------------------------------------------
    # 1. Восстанавливаем ранее полученные факты
    # --------------------------------------------------------

    try:
        raw_facts = json.loads(facts)
    except (json.JSONDecodeError, TypeError):
        raise HTTPException(
            status_code=400,
            detail="Не удалось прочитать сохранённые ответы.",
        )

    known_facts = normalize_known_facts(raw_facts)

    # --------------------------------------------------------
    # 2. Создаём окружение и запускаем CLIPS
    # --------------------------------------------------------

    try:
        env = create_environment(known_facts)

        diagnoses = collect_diagnoses(env)

        # Если диагноз уже сформирован, дальнейший опрос не нужен.
        if diagnoses:
            return render_result(
                request,
                diagnoses,
                known_facts,
            )

        asks = collect_asks(env)

        # ----------------------------------------------------
        # 3. Обрабатываем ответ на текущий вопрос
        # ----------------------------------------------------

        if qid:
            if qid not in ALL_QUESTION_IDS:
                raise HTTPException(
                    status_code=400,
                    detail="Получен неизвестный ID вопроса.",
                )

            answered = get_answered_question_ids(known_facts)

            # Если форма была отправлена повторно,
            # не добавляем второй ответ на тот же вопрос.
            if qid not in answered:

                # Нельзя отвечать на вопрос, который
                # экспертная система сейчас не задавала.
                if qid not in asks:
                    raise HTTPException(
                        status_code=400,
                        detail=(
                            "Этот вопрос сейчас не является активным. "
                            "Обновите страницу диагностики."
                        ),
                    )

                new_fact = make_answer_fact(qid, answer)

                # Удаляем старый ask-факт.
                retract_ask_fact(env, qid)

                # Добавляем ответ пользователя.
                env.assert_string(f"({new_fact})")

                known_facts.append(new_fact)

                # Запускаем правила повторно:
                # могут появиться уточняющие вопросы или диагноз.
                env.run()

        elif answer:
            raise HTTPException(
                status_code=400,
                detail="Получен ответ без идентификатора вопроса.",
            )

        # ----------------------------------------------------
        # 4. Проверяем, появился ли диагноз
        # ----------------------------------------------------

        diagnoses = collect_diagnoses(env)

        if diagnoses:
            return render_result(
                request,
                diagnoses,
                known_facts,
            )

        # ----------------------------------------------------
        # 5. Получаем актуальные вопросы
        # ----------------------------------------------------

        asks = collect_asks(env)

        next_qid = select_next_question(
            asks,
            known_facts,
        )

        # ----------------------------------------------------
        # 6. Если вопрос найден — показываем его
        # ----------------------------------------------------

        if next_qid:
            return render_question(
                request,
                next_qid,
                known_facts,
            )

        # ----------------------------------------------------
        # 7. Если вопросов и диагнозов нет — тупик
        # ----------------------------------------------------

        return render_result(
            request,
            [
                "Не удалось поставить диагноз по собранным фактам. "
                "Экспертная система не сформировала дополнительных вопросов."
            ],
            known_facts,
        )

    except HTTPException:
        raise

    except clips.CLIPSError as error:
        return render_result(
            request,
            [f"Ошибка выполнения правил CLIPS: {error}"],
            known_facts,
        )

    except Exception as error:
        return render_result(
            request,
            [f"Внутренняя ошибка приложения: {error}"],
            known_facts,
        )


# ============================================================
# ЗАПУСК
# ============================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )
