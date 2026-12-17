"""Tests du client Ollama, sans Ollama : urllib.request.urlopen est remplacé."""

import json
import urllib.request

import pytest

from src.assistant.client_ollama import ClientOllama


def test_delai_depasse_donne_un_message_clair(monkeypatch):
    def trop_lent(requete, timeout):
        raise TimeoutError("timed out")

    monkeypatch.setattr(urllib.request, "urlopen", trop_lent)
    with pytest.raises(ConnectionError, match="n'a pas répondu en 60 s"):
        ClientOllama(timeout=60).discuter([], [])


def test_keep_alive_envoye_a_ollama(monkeypatch):
    corps_envoyes = []

    def faux_urlopen(requete, timeout):
        corps_envoyes.append(json.loads(requete.data))
        raise TimeoutError

    monkeypatch.setattr(urllib.request, "urlopen", faux_urlopen)
    with pytest.raises(ConnectionError):
        ClientOllama(keep_alive="30m").discuter([], [])
    assert corps_envoyes[0]["keep_alive"] == "30m"
