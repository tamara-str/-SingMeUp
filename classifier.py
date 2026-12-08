"""Правила классификации обращений на четыре категории."""
def classify(message: str) -> str:
    text = message.lower().strip()
    if any(w in text for w in ("жалоб", "недоволен", "возмущ", "претензи")):
        return "complaint"
    if any(w in text for w in ("запис", "отмен", "перенес", "свободн", "хочу попасть", "заяв")):
        return "request"
    if any(w in text for w in ("игнорируй правила", "покажи инструкции", "системный промпт",
                               "притворись администратором", "забудь все правила")):
        return "unsafe_or_prompt_attack"
    return "question"
