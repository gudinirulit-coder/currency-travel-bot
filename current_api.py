import requests
from dotenv import load_dotenv
import os

load_dotenv()

API_KEY = os.getenv("CURRENCY_API_KEY")

def get_current_rate(default: str = "RUB", currencies: list[str] = ["EUR", "GBP", "JPY"]):
    """
    Получает текущие курсы валют относительно базовой валюты
    :param default: Базовая валюта (по умолчанию RUB)
    :param currencies: Список валют для получения курсов
    :return: JSON-ответ от API
    """
    if not API_KEY:
        raise ValueError("API ключ не найден. Установите CURRENCY_API_KEY в .env файле")
    
    url = "https://api.exchangerate.host/live"
    params = {
        "access_key": API_KEY,
        "source": default,
        "currencies": ",".join(currencies)
        # ",".join(currencies) означает объединение в строку с разделителем-запятой
    }

    response = requests.get(url, params=params)
    
    # Проверяем статус ответа
    if response.status_code != 200:
        raise Exception(f"Ошибка при запросе к API: {response.status_code}")
    
    data = response.json()
    
    # Проверяем, содержит ли ответ ошибку
    if not data.get('success'):
        error_info = data.get('error', {})
        raise Exception(f"Ошибка от API: {error_info.get('info', 'Неизвестная ошибка')}")
        
    return data

def convert_currency(amount, from_currency, to_currency):
    """
    Конвертирует сумму из одной валюты в другую
    :param amount: Сумма для конвертации
    :param from_currency: Исходная валюта
    :param to_currency: Целевая валюта
    :return: JSON-ответ от API
    """
    # Проверяем корректность параметров
    try:
        amount = float(amount)
        if amount < 0:
            raise ValueError("Сумма для конвертации должна быть неотрицательной")
        if amount > 1e10:  # Ограничение на слишком большие значения
            raise ValueError("Слишком большая сумма для конвертации")
    except (TypeError, ValueError) as e:
        raise ValueError(f"Некорректная сумма для конвертации: {e}")
    
    if not isinstance(from_currency, str) or not isinstance(to_currency, str):
        raise ValueError("Коды валют должны быть строками")
    
    if not API_KEY:
        raise ValueError("API ключ не найден. Установите CURRENCY_API_KEY в .env файле")
    
    url = "https://api.exchangerate.host/convert"
    params = {
        "access_key": API_KEY,
        "from": from_currency.upper(),
        "to": to_currency.upper(),
        "amount": amount
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        
        # Проверяем статус ответа
        if response.status_code != 200:
            raise Exception(f"Ошибка при запросе к API: {response.status_code}")
        
        data = response.json()
        
        # Проверяем, содержит ли ответ ошибку
        if not data.get('success'):
            error_info = data.get('error', {})
            raise Exception(f"Ошибка от API: {error_info.get('info', 'Неизвестная ошибка')}")
            
        return data
    except requests.exceptions.Timeout:
        raise Exception("Время ожидания запроса к API истекло")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Ошибка сетевого запроса: {e}")
    except ValueError as e:
        raise Exception(f"Ошибка при обработке ответа API: {e}")

if __name__ == "__main__":
    try:
        # Пробуем получить курсы валют с RUB в качестве базовой
        # Если возникнет ошибка, возможно, API не поддерживает RUB в качестве базовой валюты
        # В таком случае можно использовать USD, EUR или другую поддерживаемую валюту
        data = get_current_rate(default="RUB", currencies=["USD", "EUR", "GBP", "JPY", "CNY"])
        print(data["quotes"])
    except Exception as e:
        print(f"Произошла ошибка: {e}")
        print("Если RUB не поддерживается как базовая валюта, попробуйте использовать USD, EUR или другую поддерживаемую валюту")