# Telegram VPN Bot (3x-ui / VLESS+Reality)

MVP Telegram-бота для раздачи VPN-ключей (VLESS+Reality) узкому кругу пользователей (whitelist).
Бот интегрируется с панелью [3x-ui](https://github.com/MHSanaei/3x-ui) через её API.

## Требования
- VPS (Ubuntu 22.04/24.04), 1 CPU, 1 GB RAM
- Установленный Docker и docker-compose
- Установленная панель 3x-ui на этом же сервере

## Шаг 1. Настройка VPS и 3x-ui
1. Подключитесь к вашему VPS.
2. Установите панель 3x-ui официальным скриптом:
   ```bash
   bash <(curl -Ls https://raw.githubusercontent.com/mhsanaei/3x-ui/master/install.sh)
   ```
3. Зайдите в веб-интерфейс панели (по умолчанию `http://<ip>:2053`).
4. Перейдите в раздел **Inbounds** и создайте новый Inbound:
   - **Protocol**: `vless`
   - **Port**: например, `443`
   - В разделе **Network**: выберите `tcp`
   - В разделе **Security**: выберите `reality`
   - **Reality Settings**:
     - В поле **Dest** и **Server Names (SNI)** укажите домен для маскировки (например, `www.microsoft.com` или `yahoo.com`).
     - **Private Key / Public Key**: нажмите кнопку **Get new keys**, чтобы сгенерировать пару ключей.
     - **ShortIds**: сгенерируйте один или укажите свой.

### Важные Reality параметры для бота
Для того чтобы бот мог генерировать правильные ссылки `vless://`, вам необходимо собрать следующие параметры из настроек вашего Inbound в 3x-ui:
- `XUI_INBOUND_ID`: ID вашего Inbound. Можно посмотреть в левой части списка Inbounds (обычно `1`, если это первый созданный).
- `VPN_HOST`: IP-адрес вашего сервера (или домен, привязанный к нему).
- `VPN_PORT`: Порт Inbound (например, `443`).
- `REALITY_DOMAIN`: Домен, который вы указали в **Server Names (SNI)** (например, `www.microsoft.com`).
- `REALITY_PUBLIC_KEY`: Публичный ключ из вкладки Reality Settings.
- `REALITY_SHORT_ID`: ShortId из той же вкладки.

## Шаг 2. Запуск бота
1. Склонируйте этот репозиторий на сервер:
   ```bash
   git clone <URL> vpn_bot
   cd vpn_bot
   ```
2. Скопируйте `.env.example` в `.env`:
   ```bash
   cp .env.example .env
   ```
3. Отредактируйте `.env`:
   - `BOT_TOKEN`: токен от BotFather.
   - `ADMIN_IDS`: ваш Telegram ID (и других админов). Это **единственный** способ назначить первого админа! Узнать свой ID можно через `@userinfobot`.
   - Заполните настройки `XUI_*` (логин, пароль, ID инбаунда).
   - Заполните настройки `VPN_*` и `REALITY_*` параметрами, которые вы собрали на Шаге 1.
4. Запустите бота через Docker Compose:
   ```bash
   docker-compose up -d --build
   ```

## Шаг 3. Добавление пользователей
1. Напишите боту `/start`. Так как вы указали свой ID в `ADMIN_IDS`, вы имеете доступ.
2. Бот автоматически добавит вас в белый список при первом обращении.
3. Добавьте других пользователей командой (отправляется боту):
   `/add <Telegram ID> [Имя]`
4. Пользователь с указанным Telegram ID теперь может написать боту `/start` и затем `/getkey`, чтобы получить свой VLESS ключ.

## Резервное копирование
В папке `scripts/` есть скрипт `backup.sh`. Вы можете добавить его в cron для регулярного бэкапа SQLite базы:
```bash
crontab -e
# Добавить строку (выполнять каждый день в 03:00):
# 0 3 * * * cd /path/to/vpn_bot && ./scripts/backup.sh
```
