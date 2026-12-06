from hashlib import sha256

ALLOWED = {
    "Зареєстровано": "Прийнято",
    "Прийнято": "У дорозі",
    "У дорозі": "Контрольну точку пройдено",
    "Контрольну точку пройдено": "Прибуло",
    "Прибуло": "Отримано",
}

def make_hash(index, event, previous_hash):
    fields = [index, event["id"], event["order"], event["time"], event["type"],
              event["location"], event["actor"], event["status"],
              event["document_hash"], previous_hash]
    return sha256("|".join(map(str, fields)).encode("utf-8")).hexdigest()

def transition_is_valid(previous_status, new_status):
    return ALLOWED.get(previous_status) == new_status

# Негативний тест 1: змінено місце блока 3 без перерахунку hash.
# Негативний тест 2: подія "Отримано" додана до події "У дорозі".
