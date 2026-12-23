import os

import requests

from app.schemas import TRAINED_NEIGHBORHOODS, HouseFeatures

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat")
MODEL_NAME = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")


def extract_raw_features(message: str, temperature: float = 0.0) -> str:
    prompt = (
        "Extrais uniquement les caractéristiques immobilières suivantes au format JSON: "
        "area_m2, bedrooms, bathrooms, age_years, distance_center_km, neighborhood. "
        "Utilise null pour les valeurs absentes."
        f"\nDescription: {message}"
    )
    payload = {
        "model": MODEL_NAME,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "format": "json",
        "options": {"temperature": temperature},
    }
    response = requests.post(OLLAMA_URL, json=payload, timeout=120)
    response.raise_for_status()
    content = response.json()["message"]["content"]
    if not isinstance(content, str):
        raise ValueError("La reponse Ollama doit contenir un JSON sous forme de texte")
    return content


def extract_features(message: str, temperature: float = 0.0) -> HouseFeatures:
    if temperature == 0.0:
        raw = extract_raw_features(message)
    else:
        raw = extract_raw_features(message, temperature=temperature)
    features = HouseFeatures.model_validate_json(raw)

    if features.neighborhood is not None:
        normalized_neighborhood = features.neighborhood.casefold()
        if normalized_neighborhood not in {name.casefold() for name in TRAINED_NEIGHBORHOODS}:
            raise ValueError("Le quartier ne figure pas dans les categories apprises")

    return features
