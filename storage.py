seen_ids = set()

def is_new(item_id: str) -> bool:
    if item_id in seen_ids:
        return False
    seen_ids.add(item_id)
    return True
