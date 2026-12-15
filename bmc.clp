;; ============================================================
;; ЧАСТЬ 1. ВЫВОД КОНТЕКСТА ИЗ СИМПТОМОВ
;; ============================================================

(defrule infer-network-unreachable
   (symptom ping-fails)
   (not (symptom ping-succeeds))
   (not (context network-unreachable))
   (not (not-symptom ping-fails))
   =>
   (assert (context network-unreachable))
   (assert (fired infer-network-unreachable)))

(defrule infer-bmc-busy
   (symptom ipmi-bmc-busy)
   (not (context too-many-sessions))
   =>
   (assert (context too-many-sessions))
   (assert (fired infer-bmc-busy)))

;; ============================================================
;; ЧАСТЬ 2. ЗАПРОСЫ ВОПРОСОВ (ask-правила)
;; ============================================================

(defrule ask-ping
   (not (diagnosis ?))
   (not (ask ping-fails))
   (not (symptom ping-fails))
   (not (not-symptom ping-fails))
   =>
   (assert (ask ping-fails))
   (assert (fired ask-ping)))

(defrule ask-host-os
   (not (diagnosis ?))
   (not (ask host-os-running))
   (not (symptom host-os-running))
   (not (not-symptom host-os-running))
   =>
   (assert (ask host-os-running))
   (assert (fired ask-host-os)))

(defrule ask-ipmi-auth
   (not (diagnosis ?))
   (not (ask ipmi-auth-failed))
   (not (symptom ipmi-auth-failed))
   (not (not-symptom ipmi-auth-failed))
   =>
   (assert (ask ipmi-auth-failed))
   (assert (fired ask-ipmi-auth)))

(defrule ask-ipmi-timeout
   (not (diagnosis ?))
   (not (ask ipmi-connection-timeout))
   (not (symptom ipmi-connection-timeout))
   (not (not-symptom ipmi-connection-timeout))
   =>
   (assert (ask ipmi-connection-timeout))
   (assert (fired ask-ipmi-timeout)))

(defrule ask-web-ui
   (not (diagnosis ?))
   (not (ask web-ui-inaccessible))
   (not (symptom web-ui-inaccessible))
   (not (not-symptom web-ui-inaccessible))
   =>
   (assert (ask web-ui-inaccessible))
   (assert (fired ask-web-ui)))

(defrule ask-kvm-open
   (not (diagnosis ?))
   (not (ask kvm-open-failed))
   (not (symptom kvm-open-failed))
   (not (not-symptom kvm-open-failed))
   =>
   (assert (ask kvm-open-failed))
   (assert (fired ask-kvm-open)))

(defrule ask-cert
   (not (diagnosis ?))
   (not (ask certificate-error))
   (not (symptom certificate-error))
   (not (not-symptom certificate-error))
   =>
   (assert (ask certificate-error))
   (assert (fired ask-cert)))

(defrule ask-power
   (not (diagnosis ?))
   (not (ask power-control-failed))
   (not (symptom power-control-failed))
   (not (not-symptom power-control-failed))
   =>
   (assert (ask power-control-failed))
   (assert (fired ask-power)))

(defrule ask-sensor
   (not (diagnosis ?))
   (not (ask sensor-alert))
   (not (symptom sensor-alert))
   (not (not-symptom sensor-alert))
   =>
   (assert (ask sensor-alert))
   (assert (fired ask-sensor)))

(defrule ask-redfish-400
   (not (diagnosis ?))
   (not (ask redfish-400))
   (not (symptom redfish-400))
   (not (not-symptom redfish-400))
   =>
   (assert (ask redfish-400))
   (assert (fired ask-redfish-400)))

(defrule ask-redfish-403
   (not (diagnosis ?))
   (not (ask redfish-403))
   (not (symptom redfish-403))
   (not (not-symptom redfish-403))
   =>
   (assert (ask redfish-403))
   (assert (fired ask-redfish-403)))

;; --- уточняющие вопросы (контекст) ---

(defrule ask-cert-expired
   (symptom certificate-error)
   (not (diagnosis ?))
   (not (ask certificate-expired))
   (not (context certificate-expired))
   (not (not-symptom certificate-expired))
   =>
   (assert (ask certificate-expired))
   (assert (fired ask-cert-expired)))

(defrule ask-cert-untrusted
   (symptom certificate-error)
   (not (diagnosis ?))
   (not (ask certificate-untrusted))
   (not (context certificate-untrusted))
   (not (not-symptom certificate-untrusted))
   =>
   (assert (ask certificate-untrusted))
   (assert (fired ask-cert-untrusted)))

(defrule ask-wrong-username
   (symptom ipmi-auth-failed)
   (not (diagnosis ?))
   (not (ask wrong-username))
   (not (context wrong-username))
   (not (not-symptom wrong-username))
   =>
   (assert (ask wrong-username))
   (assert (fired ask-wrong-username)))

(defrule ask-wrong-password
   (symptom ipmi-auth-failed)
   (not (diagnosis ?))
   (not (ask wrong-password))
   (not (context wrong-password))
   (not (not-symptom wrong-password))
   =>
   (assert (ask wrong-password))
   (assert (fired ask-wrong-password)))

(defrule ask-privilege
   (symptom ipmi-auth-failed)
   (not (diagnosis ?))
   (not (ask insufficient-privilege))
   (not (context insufficient-privilege))
   (not (not-symptom insufficient-privilege))
   =>
   (assert (ask insufficient-privilege))
   (assert (fired ask-privilege)))

(defrule ask-kvm-port
   (symptom kvm-open-failed)
   (not (diagnosis ?))
   (not (ask kvm-port-blocked))
   (not (context kvm-port-blocked))
   (not (not-symptom kvm-port-blocked))
   =>
   (assert (ask kvm-port-blocked))
   (assert (fired ask-kvm-port)))

(defrule ask-session-full
   (symptom kvm-open-failed)
   (not (diagnosis ?))
   (not (ask too-many-sessions))
   (not (context too-many-sessions))
   (not (not-symptom too-many-sessions))
   =>
   (assert (ask too-many-sessions))
   (assert (fired ask-session-full)))

(defrule ask-dgpu
   (symptom kvm-black-screen)
   (not (diagnosis ?))
   (not (ask dgpu-installed))
   (not (context dgpu-installed))
   (not (not-symptom dgpu-installed))
   =>
   (assert (ask dgpu-installed))
   (assert (fired ask-dgpu)))

(defrule ask-redfish-type
   (symptom redfish-400)
   (not (diagnosis ?))
   (not (ask redfish-type-error))
   (not (context redfish-type-error))
   (not (not-symptom redfish-type-error))
   =>
   (assert (ask redfish-type-error))
   (assert (fired ask-redfish-type)))

(defrule ask-ping-succeeds
   (not (diagnosis ?))
   (not (ask ping-succeeds))
   (not (symptom ping-succeeds))
   (not (not-symptom ping-succeeds))
   (not (symptom ping-fails))
   =>
   (assert (ask ping-succeeds))
   (assert (fired ask-ping-succeeds)))

(defrule ask-ipmi-session-timeout
   (not (diagnosis ?))
   (not (ask ipmi-session-timeout))
   (not (symptom ipmi-session-timeout))
   (not (not-symptom ipmi-session-timeout))
   =>
   (assert (ask ipmi-session-timeout))
   (assert (fired ask-ipmi-session-timeout)))

(defrule ask-ipmi-bmc-busy
   (not (diagnosis ?))
   (not (ask ipmi-bmc-busy))
   (not (symptom ipmi-bmc-busy))
   (not (not-symptom ipmi-bmc-busy))
   =>
   (assert (ask ipmi-bmc-busy))
   (assert (fired ask-ipmi-bmc-busy)))

(defrule ask-kvm-black-screen
   (not (diagnosis ?))
   (not (ask kvm-black-screen))
   (not (symptom kvm-black-screen))
   (not (not-symptom kvm-black-screen))
   =>
   (assert (ask kvm-black-screen))
   (assert (fired ask-kvm-black-screen)))

(defrule ask-kvm-keyboard-mouse-dead
   (not (diagnosis ?))
   (not (ask kvm-keyboard-mouse-dead))
   (not (symptom kvm-keyboard-mouse-dead))
   (not (not-symptom kvm-keyboard-mouse-dead))
   =>
   (assert (ask kvm-keyboard-mouse-dead))
   (assert (fired ask-kvm-keyboard-mouse-dead)))

(defrule ask-host-os-down
   (not (diagnosis ?))
   (not (ask host-os-down))
   (not (symptom host-os-down))
   (not (not-symptom host-os-down))
   =>
   (assert (ask host-os-down))
   (assert (fired ask-host-os-down)))

(defrule ask-wrong-kg-key
   (symptom ipmi-auth-failed)
   (not (diagnosis ?))
   (not (ask wrong-kg-key))
   (not (context wrong-kg-key))
   (not (not-symptom wrong-kg-key))
   =>
   (assert (ask wrong-kg-key))
   (assert (fired ask-wrong-kg-key)))

(defrule ask-cipher-suite
   (symptom ipmi-auth-failed)
   (not (diagnosis ?))
   (not (ask cipher-suite-mismatch))
   (not (context cipher-suite-mismatch))
   (not (not-symptom cipher-suite-mismatch))
   =>
   (assert (ask cipher-suite-mismatch))
   (assert (fired ask-cipher-suite)))

(defrule ask-account-locked
   (symptom ipmi-auth-failed)
   (not (diagnosis ?))
   (not (ask account-locked))
   (not (context account-locked))
   (not (not-symptom account-locked))
   =>
   (assert (ask account-locked))
   (assert (fired ask-account-locked)))

(defrule ask-ldap-config
   (symptom ipmi-auth-failed)
   (not (diagnosis ?))
   (not (ask ldap-config-error))
   (not (context ldap-config-error))
   (not (not-symptom ldap-config-error))
   =>
   (assert (ask ldap-config-error))
   (assert (fired ask-ldap-config)))

(defrule ask-ipmi-20-disabled
   (symptom ipmi-connection-timeout)
   (not (diagnosis ?))
   (not (ask ipmi-2.0-disabled))
   (not (context ipmi-2.0-disabled))
   (not (not-symptom ipmi-2.0-disabled))
   =>
   (assert (ask ipmi-2.0-disabled))
   (assert (fired ask-ipmi-20-disabled)))

(defrule ask-bmc-ip-conflict
   (symptom ping-succeeds)
   (symptom ipmi-connection-timeout)
   (not (diagnosis ?))
   (not (ask bmc-ip-conflict))
   (not (context bmc-ip-conflict))
   (not (not-symptom bmc-ip-conflict))
   =>
   (assert (ask bmc-ip-conflict))
   (assert (fired ask-bmc-ip-conflict)))

(defrule ask-tls-version-mismatch
   (symptom web-ui-inaccessible)
   (not (diagnosis ?))
   (not (ask tls-version-mismatch))
   (not (context tls-version-mismatch))
   (not (not-symptom tls-version-mismatch))
   =>
   (assert (ask tls-version-mismatch))
   (assert (fired ask-tls-version-mismatch)))

(defrule ask-java-version
   (symptom kvm-open-failed)
   (not (diagnosis ?))
   (not (ask java-version-unsupported))
   (not (context java-version-unsupported))
   (not (not-symptom java-version-unsupported))
   =>
   (assert (ask java-version-unsupported))
   (assert (fired ask-java-version)))

(defrule ask-browser-cache
   (symptom kvm-open-failed)
   (not (diagnosis ?))
   (not (ask browser-cache-corrupt))
   (not (context browser-cache-corrupt))
   (not (not-symptom browser-cache-corrupt))
   =>
   (assert (ask browser-cache-corrupt))
   (assert (fired ask-browser-cache)))

(defrule ask-resolution-range
   (symptom kvm-black-screen)
   (not (diagnosis ?))
   (not (ask resolution-out-of-range))
   (not (context resolution-out-of-range))
   (not (not-symptom resolution-out-of-range))
   =>
   (assert (ask resolution-out-of-range))
   (assert (fired ask-resolution-range)))

(defrule ask-firmware-bug
   (symptom kvm-black-screen)
   (not (diagnosis ?))
   (not (ask firmware-bug))
   (not (context firmware-bug))
   (not (not-symptom firmware-bug))
   =>
   (assert (ask firmware-bug))
   (assert (fired ask-firmware-bug)))

(defrule ask-usb-emulation-hang
   (symptom kvm-keyboard-mouse-dead)
   (not (diagnosis ?))
   (not (ask usb-emulation-hang))
   (not (context usb-emulation-hang))
   (not (not-symptom usb-emulation-hang))
   =>
   (assert (ask usb-emulation-hang))
   (assert (fired ask-usb-emulation-hang)))

(defrule ask-sensor-hardware-fault
   (symptom sensor-alert)
   (not (diagnosis ?))
   (not (ask sensor-hardware-fault))
   (not (context sensor-hardware-fault))
   (not (not-symptom sensor-hardware-fault))
   =>
   (assert (ask sensor-hardware-fault))
   (assert (fired ask-sensor-hardware-fault)))

(defrule ask-raid-controller-error
   (symptom sensor-alert)
   (not (diagnosis ?))
   (not (ask raid-controller-error))
   (not (context raid-controller-error))
   (not (not-symptom raid-controller-error))
   =>
   (assert (ask raid-controller-error))
   (assert (fired ask-raid-controller-error)))

(defrule ask-backplane-comm-error
   (symptom sensor-alert)
   (not (diagnosis ?))
   (not (ask backplane-comm-error))
   (not (context backplane-comm-error))
   (not (not-symptom backplane-comm-error))
   =>
   (assert (ask backplane-comm-error))
   (assert (fired ask-backplane-comm-error)))

(defrule ask-pxe-mac-mismatch
   (symptom redfish-400)
   (not (diagnosis ?))
   (not (ask pxe-mac-mismatch))
   (not (context pxe-mac-mismatch))
   (not (not-symptom pxe-mac-mismatch))
   =>
   (assert (ask pxe-mac-mismatch))
   (assert (fired ask-pxe-mac-mismatch)))

;; ============================================================
;; ЧАСТЬ 3. ДИАГНОСТИЧЕСКИЕ ПРАВИЛА
;; ============================================================

(defrule auth-wrong-username
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom ipmi-auth-failed)
   (context wrong-username)
   =>
   (assert (diagnosis "Неверное имя пользователя IPMI. Проверьте учётную запись в BMC."))
   (assert (fired auth-wrong-username)))

(defrule auth-wrong-password
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom ipmi-auth-failed)
   (context wrong-password)
   =>
   (assert (diagnosis "Неверный пароль IPMI. Сбросьте пароль через локальный интерфейс или racadm/hponcfg."))
   (assert (fired auth-wrong-password)))

(defrule auth-insufficient-privilege
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom ipmi-auth-failed)
   (context insufficient-privilege)
   =>
   (assert (diagnosis "Недостаточный уровень привилегий. Используйте пользователя с ролью Administrator."))
   (assert (fired auth-insufficient-privilege)))

(defrule auth-kg-invalid
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom ipmi-auth-failed)
   (context wrong-kg-key)
   =>
   (assert (diagnosis "Неверный ключ K_g для IPMI 2.0. Сверьте ключ на BMC и клиенте."))
   (assert (fired auth-kg-invalid)))

(defrule auth-cipher-suite
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom ipmi-auth-failed)
   (context cipher-suite-mismatch)
   =>
   (assert (diagnosis "Набор шифров IPMI 2.0 не поддерживается BMC. Измените cipher suite в клиенте."))
   (assert (fired auth-cipher-suite)))

(defrule auth-ipmi-version
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom ipmi-connection-timeout)
   (context ipmi-2.0-disabled)
   =>
   (assert (diagnosis "IPMI 2.0 недоступен на BMC. Попробуйте IPMI 1.5 (--driver-type=LAN)."))
   (assert (fired auth-ipmi-version)))

(defrule auth-account-locked
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom ipmi-auth-failed)
   (context account-locked)
   =>
   (assert (diagnosis "Учётная запись заблокирована после неудачных попыток. Разблокируйте через BMC WebUI."))
   (assert (fired auth-account-locked)))

(defrule auth-ldap-misconfig
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom ipmi-auth-failed)
   (context ldap-config-error)
   =>
   (assert (diagnosis "Ошибка конфигурации LDAP/AD. Проверьте привязку и фильтры групп."))
   (assert (fired auth-ldap-misconfig)))

(defrule net-ping-fail
   (not (diagnosis ?))
   (symptom ping-fails)
   (context network-unreachable)
   =>
   (assert (diagnosis "BMC недоступен по сети. Проверьте IP, маску, шлюз и VLAN."))
   (assert (fired net-ping-fail)))

(defrule net-ip-conflict
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom ping-succeeds)
   (symptom ipmi-connection-timeout)
   (context bmc-ip-conflict)
   =>
   (assert (diagnosis "Возможен конфликт IP-адресов. Проверьте ARP-таблицу и уникальность IP BMC."))
   (assert (fired net-ip-conflict)))

(defrule net-hardware-down
   (declare (salience 20))
   (not (diagnosis ?))
   (symptom ping-fails)
   (symptom host-os-running)
   =>
   (assert (diagnosis "Сетевой порт BMC не отвечает, хотя хост работает. Проверьте кабель и индикаторы порта."))
   (assert (fired net-hardware-down)))

(defrule net-session-timeout
   (not (diagnosis ?))
   (symptom ipmi-session-timeout)
   =>
   (assert (diagnosis "Тайм-аут сессии IPMI. Увеличьте retransmission timeout или проверьте качество сети."))
   (assert (fired net-session-timeout)))

(defrule net-bmc-busy
   (not (diagnosis ?))
   (symptom ipmi-bmc-busy)
   =>
   (assert (diagnosis "BMC занят (слишком много сессий или обработка). Подождите или перезапустите BMC."))
   (assert (fired net-bmc-busy)))

(defrule net-power-control-fail
   (not (diagnosis ?))
   (symptom power-control-failed)
   (symptom ping-succeeds)
   =>
   (assert (diagnosis "BMC отвечает, но управление питанием не работает. Перезапустите BMC (reset via racadm/hponcfg)."))
   (assert (fired net-power-control-fail)))

(defrule cert-expired
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom certificate-error)
   (context certificate-expired)
   =>
   (assert (diagnosis "SSL-сертификат BMC истёк. Сгенерируйте новый и загрузите через локальный CLI."))
   (assert (fired cert-expired)))

(defrule cert-untrusted
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom certificate-error)
   (context certificate-untrusted)
   =>
   (assert (diagnosis "Сертификат не является доверенным для клиента. Добавьте CA в хранилище доверенных."))
   (assert (fired cert-untrusted)))

(defrule cert-tls-mismatch
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom web-ui-inaccessible)
   (context tls-version-mismatch)
   =>
   (assert (diagnosis "Несовпадение версии TLS между браузером и BMC. Включите TLS 1.2 на BMC."))
   (assert (fired cert-tls-mismatch)))

(defrule web-kvm-cert-fail
   (declare (salience 40))
   (not (diagnosis ?))
   (symptom kvm-open-failed)
   (symptom certificate-error)
   =>
   (assert (diagnosis "KVM не открывается из-за ошибки проверки сертификата. Обновите сертификат BMC."))
   (assert (fired web-kvm-cert-fail)))

(defrule web-kvm-port-blocked
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom kvm-open-failed)
   (context kvm-port-blocked)
   =>
   (assert (diagnosis "Порт KVM (обычно 2198/5900) заблокирован. Откройте порт на firewall."))
   (assert (fired web-kvm-port-blocked)))

(defrule web-kvm-session-full
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom kvm-open-failed)
   (context too-many-sessions)
   =>
   (assert (diagnosis "Превышено максимальное число сессий KVM. Завершите другие сессии или перезапустите BMC."))
   (assert (fired web-kvm-session-full)))

(defrule web-kvm-java
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom kvm-open-failed)
   (context java-version-unsupported)
   =>
   (assert (diagnosis "Версия Java несовместима с KVM. Установите поддерживаемую JRE или используйте HTML5-консоль."))
   (assert (fired web-kvm-java)))

(defrule kvm-resolution-limit
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom kvm-black-screen)
   (context resolution-out-of-range)
   =>
   (assert (diagnosis "Разрешение ОС превышает максимум KVM (обычно 1280x1024). Снизьте разрешение."))
   (assert (fired kvm-resolution-limit)))

(defrule kvm-dgpu-block
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom kvm-black-screen)
   (context dgpu-installed)
   =>
   (assert (diagnosis "Установленная дискретная GPU блокирует вывод BMC KVM. Это штатное поведение; извлеките dGPU для восстановления."))
   (assert (fired kvm-dgpu-block)))

(defrule kvm-usb-hang
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom kvm-keyboard-mouse-dead)
   (context usb-emulation-hang)
   =>
   (assert (diagnosis "Зависание эмуляции USB в BMC. Сбросьте USB через BMC CLI или перезапустите BMC."))
   (assert (fired kvm-usb-hang)))

(defrule kvm-cache-corrupt
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom kvm-open-failed)
   (context browser-cache-corrupt)
   =>
   (assert (diagnosis "Повреждённый кэш браузера/Java. Очистите кэш и перезапустите браузер."))
   (assert (fired kvm-cache-corrupt)))

(defrule kvm-bmc-firmware
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom kvm-black-screen)
   (context firmware-bug)
   =>
   (assert (diagnosis "Известная ошибка прошивки BMC, влияющая на KVM. Обновите BMC firmware."))
   (assert (fired kvm-bmc-firmware)))

(defrule kvm-session-stale
   (declare (salience 40))
   (not (diagnosis ?))
   (symptom kvm-open-failed)
   (symptom ipmi-bmc-busy)
   =>
   (assert (diagnosis "Зависшие сессии KVM занимают слоты. Перезапустите BMC для принудительного завершения."))
   (assert (fired kvm-session-stale)))

(defrule redfish-type-error
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom redfish-400)
   (context redfish-type-error)
   =>
   (assert (diagnosis "Неверный тип данных в теле PATCH-запроса Redfish. Проверьте схему свойства."))
   (assert (fired redfish-type-error)))

(defrule redfish-privilege
   (not (diagnosis ?))
   (symptom redfish-403)
   =>
   (assert (diagnosis "Учётные данные Redfish не имеют прав на операцию. Используйте Administrator."))
   (assert (fired redfish-privilege)))

(defrule redfish-malformed-json
   (declare (salience -10))
   (not (diagnosis ?))
   (symptom redfish-400)
   =>
   (assert (diagnosis "Тело запроса Redfish не является корректным JSON. Проверьте синтаксис."))
   (assert (fired redfish-malformed-json)))

(defrule redfish-event-buffer
   (declare (salience 20))
   (not (diagnosis ?))
   (symptom redfish-400)
   (symptom ipmi-bmc-busy)
   =>
   (assert (diagnosis "Буфер событий Redfish переполнен. Уменьшите число подписок или перезапустите BMC."))
   (assert (fired redfish-event-buffer)))

(defrule sensor-hardware-fault
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom sensor-alert)
   (context sensor-hardware-fault)
   =>
   (assert (diagnosis "Аппаратный датчик сообщает о неисправности (вентилятор/диск/CPU). Требуется замена компонента."))
   (assert (fired sensor-hardware-fault)))

(defrule sensor-raid-error
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom sensor-alert)
   (context raid-controller-error)
   =>
   (assert (diagnosis "Ошибка RAID-контроллера. Проверьте виртуальные диски и выполните сброс конфигурации при необходимости."))
   (assert (fired sensor-raid-error)))

(defrule sensor-backplane
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom sensor-alert)
   (context backplane-comm-error)
   =>
   (assert (diagnosis "Ошибка связи с backplane. Выполните сброс питания (power drain) и проверьте кабели."))
   (assert (fired sensor-backplane)))

(defrule sensor-pxe-mac
   (declare (salience 50))
   (not (diagnosis ?))
   (symptom redfish-400)
   (context pxe-mac-mismatch)
   =>
   (assert (diagnosis "MAC-адрес PXE не совпадает с ожидаемым в кластере. Исправьте запись MAC в конфигурации."))
   (assert (fired sensor-pxe-mac)))

(defrule combo-kvm-network
   (declare (salience 40))
   (not (diagnosis ?))
   (symptom kvm-open-failed)
   (symptom ping-fails)
   =>
   (assert (diagnosis "KVM не работает из-за сетевой недоступности BMC. Сначала восстановите сеть."))
   (assert (fired combo-kvm-network)))

(defrule combo-web-cert
   (declare (salience 40))
   (not (diagnosis ?))
   (symptom web-ui-inaccessible)
   (symptom certificate-error)
   =>
   (assert (diagnosis "Веб-интерфейс BMC недоступен из-за проблем с сертификатом. Обновите сертификат через локальный CLI."))
   (assert (fired combo-web-cert)))

(defrule combo-ipmi-web
   (declare (salience 20))
   (not (diagnosis ?))
   (symptom ipmi-auth-failed)
   (symptom web-ui-inaccessible)
   =>
   (assert (diagnosis "Одновременный отказ IPMI и WebUI указывает на возможный сбой BMC. Перезагрузите BMC."))
   (assert (fired combo-ipmi-web)))

(defrule combo-host-down-power
   (declare (salience 40))
   (not (diagnosis ?))
   (symptom host-os-down)
   (symptom power-control-failed)
   =>
   (assert (diagnosis "Хост выключен, управление питанием не работает. Проверьте питание и датчики."))
   (assert (fired combo-host-down-power)))

(defrule combo-dgpu-kvm-web
   (declare (salience 30))
   (not (diagnosis ?))
   (symptom kvm-black-screen)
   (symptom web-ui-inaccessible)
   (context dgpu-installed)
   =>
   (assert (diagnosis "dGPU блокирует KVM; если WebUI тоже недоступен, проверьте сеть BMC отдельно."))
   (assert (fired combo-dgpu-kvm-web)))