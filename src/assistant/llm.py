"""Client LLM minimal, écrit avec `requests` seulement.

Deux fournisseurs :
- "ollama" : API native d'Ollama (/api/chat, /api/embed), en local et sans clé ;
- "openai" : toute API compatible OpenAI (/chat/completions, /embeddings).

Format interne des messages, commun aux deux :
    {"role": "system" | "user", "content": str}
    {"role": "assistant", "content": str, "appels_outils": [{"id", "nom", "arguments"}]}
    {"role": "tool", "id_appel": str, "nom": str, "content": str}
"""
from __future__ import annotations

import json
import os
import re
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Sequence

import requests

_REFLEXION = re.compile(r"<think>.*?</think>", re.DOTALL)


class ErreurLLM(RuntimeError):
    """Le service LLM est injoignable ou a renvoyé une réponse inexploitable."""


@dataclass
class ReponseLLM:
    contenu: str = ""
    appels_outils: list[dict] = field(default_factory=list)
    tokens_entree: int = 0
    tokens_sortie: int = 0
    latence_s: float = 0.0


def _arguments_en_dict(arguments: Any) -> dict:
    if isinstance(arguments, dict):
        return arguments
    if isinstance(arguments, str):
        try:
            valeur = json.loads(arguments or "{}")
            return valeur if isinstance(valeur, dict) else {}
        except json.JSONDecodeError:
            return {}
    return {}


class ClientLLM:
    """Envoie des conversations au LLM et calcule des embeddings."""

    def __init__(self, cfg_llm: dict, cfg_embeddings: dict | None = None) -> None:
        self.cfg = cfg_llm
        self.cfg_emb = cfg_embeddings or {}
        self.session = requests.Session()

    # ------------------------------------------------------------------ conversation
    def discuter(
        self,
        messages: Sequence[dict],
        outils: Sequence[dict] | None = None,
        graine: int | None = None,
        temperature: float | None = None,
        sortie_json: bool = False,
    ) -> ReponseLLM:
        temperature = self.cfg["temperature"] if temperature is None else temperature
        debut = time.perf_counter()
        if self.cfg["fournisseur"] == "ollama":
            reponse = self._discuter_ollama(messages, outils, graine, temperature, sortie_json)
        else:
            reponse = self._discuter_openai(messages, outils, graine, temperature, sortie_json)
        reponse.latence_s = time.perf_counter() - debut
        reponse.contenu = _REFLEXION.sub("", reponse.contenu or "").strip()
        return reponse

    def _poster(self, url: str, corps: dict, cfg: dict) -> dict:
        entetes = {"Content-Type": "application/json"}
        cle = os.environ.get(cfg.get("cle_api_env", "") or "", "")
        if cle:
            entetes["Authorization"] = f"Bearer {cle}"
        # Un service local (Ollama) ne doit jamais passer par un proxy d'entreprise.
        local = any(hote in url for hote in ("://localhost", "://127.0.0.1"))
        proxies = {"http": None, "https": None} if local else None
        try:
            http = self.session.post(
                url, json=corps, headers=entetes, timeout=cfg.get("delai_s", 900), proxies=proxies
            )
        except requests.RequestException as erreur:
            raise ErreurLLM(f"Service injoignable ({url}) : {erreur}") from erreur
        if http.status_code >= 400:
            raise ErreurLLM(f"Erreur {http.status_code} sur {url} : {http.text[:300]}")
        try:
            return http.json()
        except ValueError as erreur:
            raise ErreurLLM(f"Réponse non JSON de {url}") from erreur

    def _discuter_ollama(self, messages, outils, graine, temperature, sortie_json) -> ReponseLLM:
        convertis = []
        for message in messages:
            if message["role"] == "assistant" and message.get("appels_outils"):
                convertis.append(
                    {
                        "role": "assistant",
                        "content": message.get("content") or "",
                        "tool_calls": [
                            {"function": {"name": a["nom"], "arguments": a["arguments"]}}
                            for a in message["appels_outils"]
                        ],
                    }
                )
            elif message["role"] == "tool":
                convertis.append(
                    {"role": "tool", "content": message["content"], "tool_name": message.get("nom", "")}
                )
            else:
                convertis.append({"role": message["role"], "content": message.get("content") or ""})
        options = {
            "temperature": temperature,
            "num_ctx": self.cfg.get("num_ctx", 8192),
            "num_predict": self.cfg.get("max_tokens", 800),
        }
        if graine is not None:
            options["seed"] = graine
        options.update(self.cfg.get("options") or {})  # réglages Ollama supplémentaires (num_gpu...)
        corps: dict[str, Any] = {
            "model": self.cfg["modele"],
            "messages": convertis,
            "stream": False,
            "options": options,
            "keep_alive": "30m",
        }
        if outils:
            corps["tools"] = list(outils)
        if sortie_json:
            corps["format"] = "json"
        if self.cfg.get("penser") is not None:  # modèles à raisonnement (qwen3...) : penser = false
            corps["think"] = bool(self.cfg["penser"])
        donnees = self._poster(self.cfg["url"].rstrip("/") + "/api/chat", corps, self.cfg)
        message = donnees.get("message") or {}
        appels = []
        for numero, appel in enumerate(message.get("tool_calls") or []):
            fonction = appel.get("function") or {}
            appels.append(
                {
                    "id": appel.get("id") or f"appel_{numero}",
                    "nom": fonction.get("name", ""),
                    "arguments": _arguments_en_dict(fonction.get("arguments")),
                }
            )
        return ReponseLLM(
            contenu=message.get("content") or "",
            appels_outils=appels,
            tokens_entree=int(donnees.get("prompt_eval_count") or 0),
            tokens_sortie=int(donnees.get("eval_count") or 0),
        )

    def _discuter_openai(self, messages, outils, graine, temperature, sortie_json) -> ReponseLLM:
        convertis = []
        for message in messages:
            if message["role"] == "assistant" and message.get("appels_outils"):
                convertis.append(
                    {
                        "role": "assistant",
                        "content": message.get("content") or None,
                        "tool_calls": [
                            {
                                "id": a["id"],
                                "type": "function",
                                "function": {
                                    "name": a["nom"],
                                    "arguments": json.dumps(a["arguments"], ensure_ascii=False),
                                },
                            }
                            for a in message["appels_outils"]
                        ],
                    }
                )
            elif message["role"] == "tool":
                convertis.append(
                    {"role": "tool", "tool_call_id": message.get("id_appel", ""), "content": message["content"]}
                )
            else:
                convertis.append({"role": message["role"], "content": message.get("content") or ""})
        corps: dict[str, Any] = {
            "model": self.cfg["modele"],
            "messages": convertis,
            "temperature": temperature,
            "max_tokens": self.cfg.get("max_tokens", 800),
        }
        nom_graine = self.cfg.get("parametre_graine", "seed")
        if graine is not None and nom_graine:
            corps[nom_graine] = graine
        if outils:
            corps["tools"] = list(outils)
        if sortie_json:
            corps["response_format"] = {"type": "json_object"}
        donnees = self._poster(self.cfg["url"].rstrip("/") + "/chat/completions", corps, self.cfg)
        try:
            message = donnees["choices"][0]["message"]
        except (KeyError, IndexError, TypeError) as erreur:
            raise ErreurLLM(f"Réponse inattendue : {str(donnees)[:300]}") from erreur
        appels = []
        for numero, appel in enumerate(message.get("tool_calls") or []):
            fonction = appel.get("function") or {}
            appels.append(
                {
                    "id": appel.get("id") or f"appel_{numero}",
                    "nom": fonction.get("name", ""),
                    "arguments": _arguments_en_dict(fonction.get("arguments")),
                }
            )
        usage = donnees.get("usage") or {}
        return ReponseLLM(
            contenu=message.get("content") or "",
            appels_outils=appels,
            tokens_entree=int(usage.get("prompt_tokens") or 0),
            tokens_sortie=int(usage.get("completion_tokens") or 0),
        )

    # ------------------------------------------------------------------ embeddings
    def plonger(self, textes: Sequence[str]) -> list[list[float]]:
        """Embeddings d'une liste de textes, par lots."""
        cfg = self.cfg_emb
        if not cfg:
            raise ErreurLLM("Aucune configuration d'embeddings.")
        lot = max(1, int(cfg.get("lot", 16)))
        vecteurs: list[list[float]] = []
        for debut in range(0, len(textes), lot):
            morceau = list(textes[debut : debut + lot])
            if cfg["fournisseur"] == "ollama":
                corps = {"model": cfg["modele"], "input": morceau, "keep_alive": "30m"}
                if cfg.get("options"):
                    corps["options"] = dict(cfg["options"])
                donnees = self._poster(cfg["url"].rstrip("/") + "/api/embed", corps, cfg)
                recus = donnees.get("embeddings") or []
            else:
                donnees = self._poster(
                    cfg["url"].rstrip("/") + "/embeddings", {"model": cfg["modele"], "input": morceau}, cfg
                )
                recus = [element["embedding"] for element in donnees.get("data", [])]
            if len(recus) != len(morceau):
                raise ErreurLLM(f"{len(recus)} embeddings reçus pour {len(morceau)} textes.")
            vecteurs.extend(recus)
        return vecteurs


class LLMFactice:
    """Faux LLM pour les tests : rejoue un scénario, sans réseau.

    `scenario` est soit une liste de ReponseLLM servies dans l'ordre, soit une
    fonction (messages, outils) -> ReponseLLM.
    """

    def __init__(
        self,
        scenario: Sequence[ReponseLLM] | Callable[[Sequence[dict], Sequence[dict] | None], ReponseLLM],
        dimension: int = 16,
    ) -> None:
        self.scenario = scenario
        self.appels: list[dict] = []
        self.dimension = dimension
        self._position = 0

    def discuter(self, messages, outils=None, graine=None, temperature=None, sortie_json=False) -> ReponseLLM:
        self.appels.append({"messages": list(messages), "outils": outils, "graine": graine})
        if callable(self.scenario):
            return self.scenario(messages, outils)
        if self._position >= len(self.scenario):
            raise ErreurLLM("Scénario du LLM factice épuisé.")
        reponse = self.scenario[self._position]
        self._position += 1
        return reponse

    def plonger(self, textes: Sequence[str]) -> list[list[float]]:
        """Embeddings déterministes par sac de mots haché, suffisants pour les tests."""
        import hashlib

        from .textes import tokeniser

        vecteurs = []
        for texte in textes:
            vecteur = [0.0] * self.dimension
            for mot in tokeniser(texte):
                empreinte = int(hashlib.md5(mot.encode("utf-8")).hexdigest(), 16)
                vecteur[empreinte % self.dimension] += 1.0
            vecteurs.append(vecteur)
        return vecteurs
