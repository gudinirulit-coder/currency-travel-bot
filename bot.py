import telebot
from telebot import types
import os
from dotenv import load_dotenv
import re
import shlex
from database import TravelWalletDB
from current_api import convert_currency
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

# Инициализация бота и базы данных
bot = telebot.TeleBot(os.getenv('TELEGRAM_BOT_TOKEN'))
db = TravelWalletDB()

# Словарь валют по странам (расширенный)
COUNTRY_CURRENCIES = {
    # Россия
    'россия': 'RUB', 'russia': 'RUB', 'рф': 'RUB', 'российская федерация': 'RUB',
    
    # США
    'сша': 'USD', 'usa': 'USD', 'америка': 'USD', 'соединенные штаты': 'USD',
    'united states': 'USD', 'соединённые штаты': 'USD', 'штаты': 'USD',
    
    # Китай
    'китай': 'CNY', 'china': 'CNY', 'кнр': 'CNY', 'китайская народная республика': 'CNY',
    
    # Япония
    'япония': 'JPY', 'japan': 'JPY',
    
    # Европа (EUR)
    'германия': 'EUR', 'germany': 'EUR', 'фрг': 'EUR', 'немецкая': 'EUR',
    'франция': 'EUR', 'france': 'EUR', 'французская республика': 'EUR',
    'италия': 'EUR', 'italy': 'EUR', 'итальянская республика': 'EUR',
    'испания': 'EUR', 'spain': 'EUR', 'королевство испания': 'EUR',
    'нидерланды': 'EUR', 'netherlands': 'EUR', 'голландия': 'EUR',
    'бельгия': 'EUR', 'belgium': 'EUR', 'королевство бельгия': 'EUR',
    'австрия': 'EUR', 'austria': 'EUR', 'австрийская республика': 'EUR',
    'португалия': 'EUR', 'portugal': 'EUR', 'португальская республика': 'EUR',
    'финляндия': 'EUR', 'finland': 'EUR', 'финляндская республика': 'EUR',
    'ирландия': 'EUR', 'ireland': 'EUR', 'республика ирландия': 'EUR',
    'греция': 'EUR', 'greece': 'EUR', 'греческая республика': 'EUR',
    'словакия': 'EUR', 'slovakia': 'EUR', 'словацкая республика': 'EUR',
    'словения': 'EUR', 'slovenia': 'EUR', 'республика словения': 'EUR',
    'эстония': 'EUR', 'estonia': 'EUR', 'эстонская республика': 'EUR',
    'латвия': 'EUR', 'latvia': 'EUR', 'латвийская республика': 'EUR',
    'литва': 'EUR', 'lithuania': 'EUR', 'литовская республика': 'EUR',
    'люксембург': 'EUR', 'luxembourg': 'EUR', 'великое герцогство люксембург': 'EUR',
    'мальта': 'EUR', 'malta': 'EUR', 'республика мальта': 'EUR',
    'кипр': 'EUR', 'cyprus': 'EUR', 'республика кипр': 'EUR',
    
    # Великобритания
    'великобритания': 'GBP', 'uk': 'GBP', 'англия': 'GBP', 'britain': 'GBP',
    'соединенное королевство': 'GBP', 'соединённое королевство': 'GBP',
    'united kingdom': 'GBP', 'шотландия': 'GBP', 'уэльс': 'GBP',
    
    # Другие развитые страны
    'канада': 'CAD', 'canada': 'CAD',
    'австралия': 'AUD', 'australia': 'AUD', 'австралийский союз': 'AUD',
    'швейцария': 'CHF', 'switzerland': 'CHF', 'швейцарская конфедерация': 'CHF',
    'новая зеландия': 'NZD', 'new zealand': 'NZD',
    
    # Азия
    'турция': 'TRY', 'turkey': 'TRY', 'турецкая республика': 'TRY',
    'таиланд': 'THB', 'thailand': 'THB', 'королевство таиланд': 'THB',
    'индия': 'INR', 'india': 'INR', 'республика индия': 'INR',
    'южная корея': 'KRW', 'south korea': 'KRW', 'корея': 'KRW', 'республика корея': 'KRW',
    'сингапур': 'SGD', 'singapore': 'SGD', 'республика сингапур': 'SGD',
    'малайзия': 'MYR', 'malaysia': 'MYR',
    'индонезия': 'IDR', 'indonesia': 'IDR', 'республика индонезия': 'IDR',
    'филиппины': 'PHP', 'philippines': 'PHP', 'республика филиппины': 'PHP',
    'вьетнам': 'VND', 'vietnam': 'VND', 'социалистическая республика вьетнам': 'VND',
    'гонконг': 'HKD', 'hong kong': 'HKD',
    'тайвань': 'TWD', 'taiwan': 'TWD',
    'израиль': 'ILS', 'israel': 'ILS', 'государство израиль': 'ILS',
    'оаэ': 'AED', 'uae': 'AED', 'объединенные арабские эмираты': 'AED',
    'объединённые арабские эмираты': 'AED', 'эмираты': 'AED',
    'саудовская аравия': 'SAR', 'saudi arabia': 'SAR', 'саудия': 'SAR',
    
    # Восточная Европа
    'польша': 'PLN', 'poland': 'PLN', 'республика польша': 'PLN',
    'чехия': 'CZK', 'czech republic': 'CZK', 'чешская республика': 'CZK',
    'венгрия': 'HUF', 'hungary': 'HUF', 'венгерская республика': 'HUF',
    'румыния': 'RON', 'romania': 'RON',
    'болгария': 'BGN', 'bulgaria': 'BGN', 'республика болгария': 'BGN',
    'хорватия': 'HRK', 'croatia': 'HRK', 'республика хорватия': 'HRK',
    'сербия': 'RSD', 'serbia': 'RSD', 'республика сербия': 'RSD',
    'украина': 'UAH', 'ukraine': 'UAH',
    'беларусь': 'BYN', 'belarus': 'BYN', 'белоруссия': 'BYN', 'республика беларусь': 'BYN',
    
    # Скандинавия
    'норвегия': 'NOK', 'norway': 'NOK', 'королевство норвегия': 'NOK',
    'швеция': 'SEK', 'sweden': 'SEK', 'королевство швеция': 'SEK',
    'дания': 'DKK', 'denmark': 'DKK', 'королевство дания': 'DKK',
    'исландия': 'ISK', 'iceland': 'ISK', 'республика исландия': 'ISK',
    
    # Латинская Америка
    'мексика': 'MXN', 'mexico': 'MXN', 'мексиканские соединенные штаты': 'MXN',
    'бразилия': 'BRL', 'brazil': 'BRL', 'федеративная республика бразилия': 'BRL',
    'аргентина': 'ARS', 'argentina': 'ARS', 'аргентинская республика': 'ARS',
    'чили': 'CLP', 'chile': 'CLP', 'республика чили': 'CLP',
    'колумбия': 'COP', 'colombia': 'COP', 'республика колумбия': 'COP',
    'перу': 'PEN', 'peru': 'PEN', 'республика перу': 'PEN',
    
    # Африка
    'южная африка': 'ZAR', 'south africa': 'ZAR', 'юар': 'ZAR',
    'египет': 'EGP', 'egypt': 'EGP', 'арабская республика египет': 'EGP',
    'марокко': 'MAD', 'morocco': 'MAD', 'королевство марокко': 'MAD',
    
    # Прямые коды валют (если пользователь введет код)
    'rub': 'RUB', 'usd': 'USD', 'eur': 'EUR', 'gbp': 'GBP', 'jpy': 'JPY',
    'cny': 'CNY', 'cad': 'CAD', 'aud': 'AUD', 'chf': 'CHF', 'nzd': 'NZD',
    'try': 'TRY', 'thb': 'THB', 'inr': 'INR', 'krw': 'KRW', 'sgd': 'SGD',
    'myr': 'MYR', 'idr': 'IDR', 'php': 'PHP', 'vnd': 'VND', 'hkd': 'HKD',
    'twd': 'TWD', 'ils': 'ILS', 'aed': 'AED', 'sar': 'SAR', 'pln': 'PLN',
    'czk': 'CZK', 'huf': 'HUF', 'ron': 'RON', 'bgn': 'BGN', 'hrk': 'HRK',
    'rsd': 'RSD', 'uah': 'UAH', 'byn': 'BYN', 'nok': 'NOK', 'sek': 'SEK',
    'dkk': 'DKK', 'isk': 'ISK', 'mxn': 'MXN', 'brl': 'BRL', 'ars': 'ARS',
    'clp': 'CLP', 'cop': 'COP', 'pen': 'PEN', 'zar': 'ZAR', 'egp': 'EGP',
    'mad': 'MAD'
}

# Состояния пользователей
user_states = {}

class UserState:
    IDLE = "idle"
    CREATING_TRIP_HOME = "creating_trip_home"
    CREATING_TRIP_DEST = "creating_trip_dest"
    CREATING_TRIP_AMOUNT = "creating_trip_amount"
    CREATING_TRIP_RATE_CONFIRM = "creating_trip_rate_confirm"
    CREATING_TRIP_MANUAL_RATE = "creating_trip_manual_rate"
    SETTING_RATE = "setting_rate"

def get_user_state(user_id):
    user_state_obj = user_states.get(user_id, {'state': UserState.IDLE, 'data': {}})
    return user_state_obj.get('state', UserState.IDLE)

def set_user_state(user_id, state, data=None):
    user_states[user_id] = {'state': state, 'data': data or {}}

def get_user_data(user_id):
    return user_states.get(user_id, {}).get('data', {})

def validate_numeric_input(text, min_value=0, max_value=float('inf')):
    """Проверка числового ввода на корректность и диапазон"""
    try:
        value = float(text.replace(',', '.'))
        if value < min_value:
            return None, f"Значение должно быть не меньше {min_value}"
        if value > max_value:
            return None, f"Значение должно быть не больше {max_value}"
        # Проверяем на разумные ограничения, чтобы избежать переполнения
        if value > 1e10:
            return None, "Слишком большое значение"
        return value, None
    except ValueError:
        return None, "Введите корректное число"

def get_currency_from_country(country_name):
    """Получение валюты по названию страны с улучшенным распознаванием"""
    country_lower = country_name.lower().strip()
    
    # Прямое совпадение
    if country_lower in COUNTRY_CURRENCIES:
        return COUNTRY_CURRENCIES[country_lower]
    
    # Поиск частичного совпадения
    for country_key, currency in COUNTRY_CURRENCIES.items():
        if country_lower in country_key or country_key in country_lower:
            return currency
    
    # Поиск по началу строки
    for country_key, currency in COUNTRY_CURRENCIES.items():
        if country_key.startswith(country_lower) or country_lower.startswith(country_key):
            return currency
    
    # Поиск с учетом возможных опечаток (расстояние Левенштейна)
    def levenshtein_distance(s1, s2):
        if len(s1) < len(s2):
            return levenshtein_distance(s2, s1)
        if len(s2) == 0:
            return len(s1)
        
        previous_row = list(range(len(s2) + 1))
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        return previous_row[-1]
    
    # Ищем наиболее похожую страну (максимум 2 опечатки)
    best_match = None
    min_distance = float('inf')
    
    for country_key, currency in COUNTRY_CURRENCIES.items():
        distance = levenshtein_distance(country_lower, country_key)
        if distance <= 2 and distance < min_distance and len(country_key) > 2:
            min_distance = distance
            best_match = currency
    
    return best_match

def get_country_suggestions(country_name):
    """Получение предложений похожих стран"""
    country_lower = country_name.lower().strip()
    suggestions = []
    
    # Ищем страны, содержащие введенный текст
    for country_key in COUNTRY_CURRENCIES.keys():
        if len(country_key) > 2 and (country_lower in country_key or country_key in country_lower):
            suggestions.append(country_key.title())
    
    # Убираем дубликаты и коды валют
    suggestions = list(set([s for s in suggestions if len(s) > 3]))
    return suggestions[:5]

def format_amount(amount):
    """Форматирование суммы для отображения"""
    return f"{amount:,.2f}".replace(',', ' ')

def create_main_menu():
    """Создание главного inline-меню"""
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("🆕 Новое путешествие", callback_data="new_trip"),
        types.InlineKeyboardButton("🎒 Мои путешествия", callback_data="my_trips")
    )
    markup.add(
        types.InlineKeyboardButton("💰 Баланс", callback_data="balance"),
        types.InlineKeyboardButton("📊 История расходов", callback_data="history")
    )
    markup.add(
        types.InlineKeyboardButton("💱 Изменить курс", callback_data="change_rate")
    )
    return markup

def create_expense_confirmation(amount_dest, amount_home, dest_currency, home_currency, description=None):
    """Создание кнопок подтверждения расхода"""
    # Обновляем callback_data для передачи описания
    callback_data = f"expense_yes_{amount_dest}_{amount_home}"
    if description:
        # Кодируем описание, заменяя пробелы на подчеркивания
        desc_encoded = description.replace(' ', '_')
        callback_data += f"_{desc_encoded}"
    
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("✅ Да", callback_data=callback_data),
        types.InlineKeyboardButton("❌ Нет", callback_data="expense_no")
    )
    return markup

@bot.message_handler(commands=['start'])
def start_command(message):
    user_id = message.from_user.id
    
    # Добавляем пользователя в базу данных
    db.add_user(
        user_id=user_id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name
    )
    
    set_user_state(user_id, UserState.IDLE)
    
    welcome_text = (
        "🌍 Добро пожаловать в Валютный Кошелек Путешественника!\n\n"
        "Этот бот поможет вам:\n"
        "• Создавать кошельки для разных стран\n"
        "• Отслеживать расходы в поездках\n"
        "• Конвертировать валюты по актуальным курсам\n"
        "• Вести историю трат\n\n"
        "Выберите действие:"
    )
    
    bot.send_message(message.chat.id, welcome_text, reply_markup=create_main_menu())

@bot.message_handler(commands=['menu'])
def menu_command(message):
    bot.send_message(message.chat.id, "Главное меню:", reply_markup=create_main_menu())

@bot.message_handler(commands=['newtrip'])
def newtrip_command(message):
    start_trip_creation(message.chat.id)

@bot.message_handler(commands=['balance'])
def balance_command(message):
    show_balance(message.chat.id)

@bot.message_handler(commands=['history'])
def history_command(message):
    show_history(message.chat.id)

@bot.message_handler(commands=['switch'])
def switch_command(message):
    show_trips(message.chat.id)

@bot.message_handler(commands=['setrate'])
def setrate_command(message):
    start_rate_change(message.chat.id)

def start_trip_creation(chat_id):
    """Начало создания нового путешествия"""
    user_id = chat_id  # Используем chat_id как user_id, так как в Telegram они совпадают для личных сообщений
    set_user_state(user_id, UserState.CREATING_TRIP_HOME)
    bot.send_message(chat_id, "🏠 Введите страну отправления (например: Россия):")

def show_balance(chat_id):
    """Показ текущего баланса"""
    active_trip = db.get_active_trip(chat_id)
    
    if not active_trip:
        bot.send_message(chat_id, "❌ У вас нет активного путешествия. Создайте новое!", 
                        reply_markup=create_main_menu())
        return
    
    balance_text = (
        f"💰 Баланс путешествия \"{active_trip['name']}\":\n\n"
        f"💵 {format_amount(active_trip['current_balance_dest'])} {active_trip['destination_currency']}\n"
        f"🏠 {format_amount(active_trip['current_balance_home'])} {active_trip['home_currency']}\n\n"
        f"📈 Курс: 1 {active_trip['destination_currency']} = "
        f"{active_trip['exchange_rate']:.4f} {active_trip['home_currency']}"
    )
    
    bot.send_message(chat_id, balance_text, reply_markup=create_main_menu())

def show_history(chat_id):
    """Показ истории расходов"""
    active_trip = db.get_active_trip(chat_id)
    
    if not active_trip:
        bot.send_message(chat_id, "❌ У вас нет активного путешествия.", 
                        reply_markup=create_main_menu())
        return
    
    expenses = db.get_trip_expenses(active_trip['id'])
    
    if not expenses:
        bot.send_message(chat_id, "📊 История расходов пуста.", 
                        reply_markup=create_main_menu())
        return
    
    history_text = f"📊 История расходов \"{active_trip['name']}\":\n\n"
    
    for expense in expenses[:10]:  # Показываем последние 10 расходов
        date = expense['created_at'][:16].replace('T', ' ')
        description = f" ({expense['description']})" if expense['description'] else ""
        history_text += (
            f"📅 {date}\n"
            f"💸 {format_amount(expense['amount_dest'])} {active_trip['destination_currency']} = "
            f"{format_amount(expense['amount_home'])} {active_trip['home_currency']}{description}\n\n"
        )
    
    if len(expenses) > 10:
        history_text += f"... и еще {len(expenses) - 10} расходов"
    
    bot.send_message(chat_id, history_text, reply_markup=create_main_menu())

def show_trips(chat_id):
    """Показ списка путешествий для переключения"""
    trips = db.get_user_trips(chat_id)
    
    if not trips:
        bot.send_message(chat_id, "❌ У вас нет путешествий. Создайте новое!", 
                        reply_markup=create_main_menu())
        return
    
    markup = types.InlineKeyboardMarkup()
    
    for trip in trips:
        status = "🟢" if trip['is_active'] else "⚪"
        button_text = f"{status} {trip['name']} ({trip['destination_currency']})"
        markup.add(types.InlineKeyboardButton(button_text, callback_data=f"switch_{trip['id']}"))
    
    markup.add(types.InlineKeyboardButton("🔙 Назад", callback_data="main_menu"))
    
    bot.send_message(chat_id, "🎒 Выберите путешествие:", reply_markup=markup)

def start_rate_change(chat_id):
    """Начало изменения курса"""
    active_trip = db.get_active_trip(chat_id)
    
    if not active_trip:
        bot.send_message(chat_id, "❌ У вас нет активного путешествия.",
                        reply_markup=create_main_menu())
        return
    
    user_id = chat_id  # Используем chat_id как user_id
    set_user_state(user_id, UserState.SETTING_RATE, {'trip_id': active_trip['id']})
    
    current_rate_text = (
        f"💱 Текущий курс для \"{active_trip['name']}\":\n"
        f"1 {active_trip['destination_currency']} = {active_trip['exchange_rate']:.4f} {active_trip['home_currency']}\n\n"
        f"Введите новый курс:"
    )
    
    bot.send_message(chat_id, current_rate_text)

@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    chat_id = call.message.chat.id
    data = call.data
    
    try:
        if data == "new_trip":
            start_trip_creation(chat_id)
        elif data == "my_trips":
            show_trips(chat_id)
        elif data == "balance":
            show_balance(chat_id)
        elif data == "history":
            show_history(chat_id)
        elif data == "change_rate":
            start_rate_change(chat_id)
        elif data == "main_menu":
            bot.edit_message_text("Главное меню:", chat_id, call.message.message_id, 
                                reply_markup=create_main_menu())
        elif data.startswith("switch_"):
            trip_id = int(data.split("_")[1])
            if db.set_active_trip(chat_id, trip_id):
                trip = db.get_trip_by_id(trip_id)
                bot.answer_callback_query(call.id, f"✅ Переключено на {trip['name']}")
                show_balance(chat_id)
            else:
                bot.answer_callback_query(call.id, "❌ Ошибка переключения")
        elif data.startswith("expense_yes_"):
            parts = data.split("_")
            amount_dest = float(parts[2])
            amount_home = float(parts[3])
            
            # Проверяем, есть ли описание
            description = None
            if len(parts) > 4:
                # Декодируем описание
                description = "_".join(parts[4:]).replace('_', ' ')
            
            active_trip = db.get_active_trip(chat_id)
            if active_trip:
                db.add_expense(active_trip['id'], amount_dest, amount_home, description)
                if description:
                    bot.edit_message_text(
                        f"✅ Расход записан!\n\n"
                        f"💸 {format_amount(amount_dest)} {active_trip['destination_currency']} = "
                        f"{format_amount(amount_home)} {active_trip['home_currency']}\n"
                        f"📝 Описание: {description}",
                        chat_id, call.message.message_id
                    )
                else:
                    bot.edit_message_text(
                        f"✅ Расход записан!\n\n"
                        f"💸 {format_amount(amount_dest)} {active_trip['destination_currency']} = "
                        f"{format_amount(amount_home)} {active_trip['home_currency']}",
                        chat_id, call.message.message_id
                    )
                show_balance(chat_id)
        elif data == "expense_no":
            bot.edit_message_text("❌ Расход не записан.", chat_id, call.message.message_id)
        elif data == 'rate_yes':
            user_id = chat_id  # Используем chat_id как user_id
            user_data = get_user_data(user_id)
            user_data['exchange_rate'] = user_data['api_rate']
            set_user_state(user_id, UserState.CREATING_TRIP_AMOUNT, user_data)
            
            bot.edit_message_text(
                f"✅ Курс принят: 1 {user_data['dest_currency']} = {user_data['api_rate']:.4f} {user_data['home_currency']}\n\n"
                f"💰 Введите начальную сумму в {user_data['home_currency']}:",
                chat_id, call.message.message_id
            )
        elif data == 'rate_manual':
            user_id = chat_id  # Используем chat_id как user_id
            user_data = get_user_data(user_id)
            set_user_state(user_id, UserState.CREATING_TRIP_MANUAL_RATE, user_data)
            
            bot.edit_message_text(
                f"💱 Введите курс обмена вручную:\n"
                f"1 {user_data['dest_currency']} = ? {user_data['home_currency']}",
                chat_id, call.message.message_id
            )
            
        bot.answer_callback_query(call.id)
        
    except Exception as e:
        logger.error(f"Ошибка в callback_handler: {e}")
        bot.answer_callback_query(call.id, "❌ Произошла ошибка")

@bot.message_handler(func=lambda message: True)
def message_handler(message):
    user_id = message.from_user.id
    chat_id = message.chat.id
    text = message.text.strip()
    
    current_state = get_user_state(user_id)
    
    try:
        # Проверяем, является ли сообщение числом или форматом "сумма, описание" (потенциальный расход)
        if current_state == UserState.IDLE:
            # Проверяем формат "сумма, описание"
            if ',' in text:
                parts = text.split(',', 1)  # Разделяем только по первому запятому
                amount_part = parts[0].strip()
                description = parts[1].strip()
                
                # Проверяем, является ли первая часть числом
                if re.match(r'^\d+([.,]\d+)?$', amount_part):
                    handle_expense_input(chat_id, amount_part, description)
                    return
            # Если не формат "сумма, описание", проверяем обычное число
            elif re.match(r'^\d+([.,]\d+)?$', text):
                handle_expense_input(chat_id, text)
                return
        
        # Обработка состояний создания путешествия
        if current_state == UserState.CREATING_TRIP_HOME:
            handle_home_country_input(chat_id, text)
        elif current_state == UserState.CREATING_TRIP_DEST:
            handle_dest_country_input(chat_id, text)
        elif current_state == UserState.CREATING_TRIP_AMOUNT:
            handle_initial_amount_input(chat_id, text)
        elif current_state == UserState.CREATING_TRIP_MANUAL_RATE:
            handle_manual_rate_input(chat_id, text)
        elif current_state == UserState.SETTING_RATE:
            handle_rate_change_input(chat_id, text)
        else:
            # Неизвестная команда
            bot.send_message(chat_id, "❓ Не понимаю. Используйте меню:", 
                           reply_markup=create_main_menu())
            
    except Exception as e:
        logger.error(f"Ошибка в message_handler: {e}")
        bot.send_message(chat_id, "❌ Произошла ошибка. Попробуйте еще раз.", 
                        reply_markup=create_main_menu())
        set_user_state(user_id, UserState.IDLE)

def handle_expense_input(chat_id, amount_text, description=None):
    """Обработка ввода суммы расхода"""
    active_trip = db.get_active_trip(chat_id)
    
    if not active_trip:
        bot.send_message(chat_id, "❌ У вас нет активного путешествия. Создайте новое!",
                        reply_markup=create_main_menu())
        return
    
    # Проверяем числовое значение
    amount_dest, error_msg = validate_numeric_input(amount_text)
    if amount_dest is None:
        bot.send_message(chat_id, error_msg)
        return
    
    # Проверяем, достаточно ли средств на балансе
    if amount_dest > active_trip['current_balance_dest']:
        bot.send_message(chat_id,
                        f"❌ Недостаточно средств для расхода.\n"
                        f"Доступно: {format_amount(active_trip['current_balance_dest'])} {active_trip['destination_currency']}")
        return
    
    amount_home = amount_dest * active_trip['exchange_rate']
    
    expense_text = (
        f"💸 {format_amount(amount_dest)} {active_trip['destination_currency']} = "
        f"{format_amount(amount_home)} {active_trip['home_currency']}\n"
    )
    
    if description:
        expense_text += f"📝 Описание: {description}\n"
    
    expense_text += "\nУчесть как расход?"
    
    markup = create_expense_confirmation(amount_dest, amount_home,
                                       active_trip['destination_currency'],
                                       active_trip['home_currency'],
                                       description)
    
    bot.send_message(chat_id, expense_text, reply_markup=markup)

def handle_home_country_input(chat_id, country):
    """Обработка ввода страны отправления"""
    currency = get_currency_from_country(country)
    
    if not currency:
        # Предлагаем похожие варианты
        suggestions = get_country_suggestions(country)
        error_msg = f"❌ Не могу определить валюту для страны \"{country}\".\n\n"
        
        if suggestions:
            error_msg += "Возможно, вы имели в виду:\n"
            for suggestion in suggestions[:5]:  # Показываем до 5 вариантов
                error_msg += f"• {suggestion}\n"
            error_msg += "\n"
        
        error_msg += "Или используйте код валюты (например: RUB, USD, EUR)"
        bot.send_message(chat_id, error_msg)
        return
    
    user_id = chat_id  # Используем chat_id как user_id
    user_data = get_user_data(user_id)
    user_data['home_country'] = country
    user_data['home_currency'] = currency
    
    set_user_state(user_id, UserState.CREATING_TRIP_DEST, user_data)
    bot.send_message(chat_id, f"✅ Страна отправления: {country} ({currency})\n\n"
                             f"🎯 Теперь введите страну назначения:")

def handle_dest_country_input(chat_id, country):
    """Обработка ввода страны назначения"""
    currency = get_currency_from_country(country)
    
    if not currency:
        # Предлагаем похожие варианты
        suggestions = get_country_suggestions(country)
        error_msg = f"❌ Не могу определить валюту для страны \"{country}\".\n\n"
        
        if suggestions:
            error_msg += "Возможно, вы имели в виду:\n"
            for suggestion in suggestions[:5]:  # Показываем до 5 вариантов
                error_msg += f"• {suggestion}\n"
            error_msg += "\n"
        
        error_msg += "Или используйте код валюты (например: CNY, JPY, EUR)"
        bot.send_message(chat_id, error_msg)
        return
    
    user_id = chat_id  # Используем chat_id как user_id
    user_data = get_user_data(user_id)
    user_data['dest_country'] = country
    user_data['dest_currency'] = currency
    
    # Получаем текущий курс через API
    try:
        api_response = convert_currency(1, currency, user_data['home_currency'])
        current_rate = api_response['result']
        
        user_data['api_rate'] = current_rate
        
        rate_text = (
            f"✅ Страна назначения: {country} ({currency})\n\n"
            f"📈 Текущий курс:\n"
            f"1 {currency} = {current_rate:.4f} {user_data['home_currency']}\n\n"
            f"Использовать этот курс?"
        )
        
        markup = types.InlineKeyboardMarkup()
        markup.add(
            types.InlineKeyboardButton("✅ Да", callback_data="rate_yes"),
            types.InlineKeyboardButton("❌ Ввести вручную", callback_data="rate_manual")
        )
        
        set_user_state(user_id, UserState.CREATING_TRIP_RATE_CONFIRM, user_data)
        bot.send_message(chat_id, rate_text, reply_markup=markup)
        
    except Exception as e:
        logger.error(f"Ошибка получения курса: {e}")
        bot.send_message(chat_id,
                        f"❌ Не удалось получить текущий курс для {currency}.\n"
                        f"Введите курс обмена вручную:\n"
                        f"1 {currency} = ? {user_data['home_currency']}")
        set_user_state(user_id, UserState.CREATING_TRIP_MANUAL_RATE, user_data)

def handle_initial_amount_input(chat_id, amount_text):
    """Обработка ввода начальной суммы"""
    amount, error_msg = validate_numeric_input(amount_text, min_value=0.01)
    if amount is None:
        bot.send_message(chat_id, error_msg)
        return
    
    user_id = chat_id  # Используем chat_id как user_id
    user_data = get_user_data(user_id)
    
    # Конвертируем начальную сумму в валюту назначения
    amount_dest = amount / user_data['exchange_rate']
    
    # Создаем путешествие
    trip_name = f"{user_data['home_country']} → {user_data['dest_country']}"
    
    trip_id = db.create_trip(
        user_id=user_id,
        name=trip_name,
        home_currency=user_data['home_currency'],
        destination_currency=user_data['dest_currency'],
        exchange_rate=user_data['exchange_rate'],
        initial_amount_home=amount,
        initial_amount_dest=amount_dest
    )
    
    success_text = (
        f"🎉 Путешествие создано!\n\n"
        f"📍 {trip_name}\n"
        f"💰 Начальный баланс:\n"
        f"🏠 {format_amount(amount)} {user_data['home_currency']}\n"
        f"💵 {format_amount(amount_dest)} {user_data['dest_currency']}\n\n"
        f"📈 Курс: 1 {user_data['dest_currency']} = {user_data['exchange_rate']:.4f} {user_data['home_currency']}\n\n"
        f"Теперь просто отправляйте числа для учета расходов!"
    )
    
    set_user_state(user_id, UserState.IDLE)
    bot.send_message(chat_id, success_text, reply_markup=create_main_menu())

def handle_manual_rate_input(chat_id, rate_text):
    """Обработка ввода курса вручную"""
    rate, error_msg = validate_numeric_input(rate_text, min_value=0.0001)
    if rate is None:
        bot.send_message(chat_id, error_msg)
        return
    
    user_id = chat_id  # Используем chat_id как user_id
    user_data = get_user_data(user_id)
    user_data['exchange_rate'] = rate
    
    set_user_state(user_id, UserState.CREATING_TRIP_AMOUNT, user_data)
    
    bot.send_message(chat_id,
                    f"✅ Курс установлен: 1 {user_data['dest_currency']} = {rate:.4f} {user_data['home_currency']}\n\n"
                    f"💰 Введите начальную сумму в {user_data['home_currency']}:")

def handle_rate_change_input(chat_id, rate_text):
    """Обработка изменения курса"""
    rate, error_msg = validate_numeric_input(rate_text, min_value=0.0001)
    if rate is None:
        bot.send_message(chat_id, error_msg)
        return
    
    user_id = chat_id  # Используем chat_id как user_id
    user_data = get_user_data(user_id)
    trip_id = user_data['trip_id']
    
    if db.update_exchange_rate(trip_id, rate):
        trip = db.get_trip_by_id(trip_id)
        bot.send_message(chat_id,
                       f"✅ Курс обновлен!\n\n"
                       f"💱 Новый курс для \"{trip['name']}\":\n"
                       f"1 {trip['destination_currency']} = {rate:.4f} {trip['home_currency']}",
                       reply_markup=create_main_menu())
    else:
        bot.send_message(chat_id, "❌ Ошибка обновления курса.",
                       reply_markup=create_main_menu())
    
    set_user_state(user_id, UserState.IDLE)

if __name__ == '__main__':
    print("🤖 Бот запущен...")
    try:
        bot.infinity_polling()
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        print(f"❌ Критическая ошибка: {e}")