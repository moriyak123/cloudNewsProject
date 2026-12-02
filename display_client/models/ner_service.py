"""
NER Model
Extracts named entities (people, places, organizations...) using the Hugging Face Inference API.
"""

import requests

from config import settings


class NERService:
    def __init__(self, hf_token: str):
        self.headers = {"Authorization": f"Bearer {hf_token}"}

    # Removes special prefixes (##, Ġ, ▁) and identifies subword tokens.
    def _normalize_token(self, token: str):
        if token.startswith("##"):
            return token[2:], True
        if token.startswith("Ġ") or token.startswith("▁"):
            return token[1:], False
        return token, False

    # Removes duplicate words from an entity name to avoid repetition.
    # Example: 'New York York' -> 'New York'
    def _clean_entity_name(self, name: str):
        seen = set()
        unique_words = []
        for w in name.split():
            if w.lower() not in seen:
                unique_words.append(w)
                seen.add(w.lower())
        return " ".join(unique_words)

    def extract_entities(self, text: str):
        payload = {"inputs": text}
        try:
            response = requests.post(
                settings.HF_NER_URL,
                headers=self.headers,
                json=payload,
                timeout=20,
            )
            entities = []
            if response.status_code == 200:
                data = response.json()
                current = None
                for e in data:
                    raw_word = e.get("word", "")
                    ent_type = e.get("entity_group") or e.get("entity")
                    token, is_subword = self._normalize_token(raw_word)

                    if is_subword:
                        if current:
                            current["name"] += token
                        else:
                            current = {"name": token, "type": ent_type}
                    else:
                        if current is None:
                            current = {"name": token, "type": ent_type}
                        elif current["type"] == ent_type:
                            current["name"] += " " + token
                        else:
                            current["name"] = self._clean_entity_name(current["name"])
                            entities.append(current)
                            current = {"name": token, "type": ent_type}

                if current:
                    current["name"] = self._clean_entity_name(current["name"])
                    entities.append(current)

                # Debug info
                for ent in entities:
                    print(f"[NER RESULT] {ent['name']} ({ent['type']})")

            return entities

        except Exception as e:
            print("NER error:", e)
            return []
