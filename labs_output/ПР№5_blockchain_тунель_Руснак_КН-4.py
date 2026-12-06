from hashlib import sha256

def block_hash(index, event, previous_hash):
    fields = [index, event["id"], event["time"], event["type"], event["object"],
              event["actor"], event["status"], event["location"], previous_hash]
    return sha256("|".join(map(str, fields)).encode("utf-8")).hexdigest()

def validate_chain(chain):
    result = []
    for i, block in enumerate(chain):
        calculated = block_hash(i, block["event"], block["previous_hash"])
        own_ok = calculated == block["hash"]
        link_ok = i == 0 or block["previous_hash"] == chain[i - 1]["hash"]
        result.append((i, own_ok, link_ok))
    return result

# Після зміни даних EV-013-02 без перерахунку hash:
# блок 2 має помилку власного хешу, а блок 3 — помилку посилання.
