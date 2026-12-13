# expert_system/questions.py

# Базовые симптомы (верхний уровень опроса)
SYMPTOM_QUESTIONS = {
    "ping-fails": "Пингуется ли BMC по сети (ping не проходит)?",
    "ping-succeeds": "Ping до BMC проходит успешно?",
    "host-os-running": "Хост-ОС работает (сервер включён)?",
    "host-os-down": "Хост-ОС не работает (сервер выключен)?",
    "ipmi-auth-failed": "Возникает ошибка аутентификации IPMI?",
    "ipmi-connection-timeout": "Возникает тайм-аут подключения по IPMI?",
    "ipmi-session-timeout": "Возникает тайм-аут сессии IPMI?",
    "ipmi-bmc-busy": "BMC сообщает о занятости (busy)?",
    "web-ui-inaccessible": "Недоступен веб-интерфейс BMC?",
    "kvm-open-failed": "Не удаётся открыть KVM-консоль?",
    "kvm-black-screen": "KVM открывается, но экран чёрный?",
    "kvm-keyboard-mouse-dead": "В KVM не работают клавиатура/мышь?",
    "certificate-error": "Появляется ошибка сертификата?",
    "power-control-failed": "Управление питанием через BMC не работает?",
    "sensor-alert": "Есть предупреждения датчиков (sensor alert)?",
    "redfish-400": "Redfish возвращает ошибку 400?",
    "redfish-403": "Redfish возвращает ошибку 403?",
}

# Уточняющие контекстные вопросы
CONTEXT_QUESTIONS = {
    # IPMI-аутентификация
    "wrong-username": "Возможно, неверное имя пользователя IPMI?",
    "wrong-password": "Возможно, неверный пароль IPMI?",
    "insufficient-privilege": "У пользователя достаточно привилегий (роль Administrator)?",
    "wrong-kg-key": "Ключ K_g совпадает на BMC и клиенте?",
    "cipher-suite-mismatch": "Набор шифров IPMI 2.0 поддерживается BMC?",
    "account-locked": "Учётная запись заблокирована после неудачных попыток?",
    "ldap-config-error": "Используется LDAP/AD, и есть ошибки конфигурации?",
    "ipmi-2.0-disabled": "IPMI 2.0 отключён на BMC?",

    # Сеть
    "network-unreachable": "Сеть до BMC недоступна (VLAN/IP/шлюз)?",
    "bmc-ip-conflict": "Возможен конфликт IP-адресов BMC?",

    # Сертификаты и TLS
    "certificate-expired": "Сертификат BMC истёк?",
    "certificate-untrusted": "Сертификат BMC не является доверенным для клиента?",
    "tls-version-mismatch": "Возможно несовпадение версии TLS (клиент/BMC)?",

    # KVM
    "kvm-port-blocked": "Порт KVM (2198/5900) заблокирован firewall?",
    "too-many-sessions": "Открыто слишком много сессий (KVM/IPMI)?",
    "java-version-unsupported": "Версия Java несовместима с KVM?",
    "browser-cache-corrupt": "Кэш браузера/Java мог повредиться?",
    "resolution-out-of-range": "Разрешение ОС выше 1280x1024?",
    "usb-emulation-hang": "Эмуляция USB могла зависнуть?",
    "dgpu-installed": "Установлена дискретная GPU (dGPU)?",
    "firmware-bug": "Известны ошибки прошивки BMC, влияющие на KVM?",

    # Redfish
    "redfish-type-error": "В запросе Redfish неверный тип данных?",
    "pxe-mac-mismatch": "MAC-адрес PXE не совпадает с ожидаемым в кластере?",

    # Датчики
    "sensor-hardware-fault": "Датчик указывает на аппаратную неисправность?",
    "raid-controller-error": "Есть ошибка RAID-контроллера?",
    "backplane-comm-error": "Есть ошибка связи с backplane?",
}

# Объединённый словарь для отображения
QUESTION_TEXT = {**SYMPTOM_QUESTIONS, **CONTEXT_QUESTIONS}