"""Versão em inglês de uma pergunta de astrologia, só para a BUSCA no índice.

O modelo de embeddings do RAG (bge-small-en) só entende inglês, então livros em inglês (ex.: Woolfolk) não
aparecem em buscas em português. Aqui trocamos os termos de astrologia por equivalentes em inglês; a resposta
ao usuário continua sendo escrita em português.
"""
import re
import unicodedata
from typing import List, Optional

# Termos (sem acento, minúsculos) -> inglês. A ordem importa só para frases: as mais longas vêm antes.
_FRASES = [
    ("mapa astral", "birth chart"), ("mapa natal", "birth chart"), ("nodo norte", "north node"), ("nodo sul", "south node"),
    ("nodos lunares", "lunar nodes"), ("nodo lunar", "lunar nodes"), ("signo solar", "sun sign"), ("signo lunar", "moon sign"),
    ("regente do ascendente", "chart ruler"), ("revolucao solar", "solar return"), ("meio do ceu", "midheaven"),
    # numerologia (os livros em inglês usam estes nomes)
    ("numero de expressao", "expression number"), ("numero de destino", "expression number"),
    ("numero de personalidade", "personality number"), ("caminho do destino", "life path"),
    ("caminho de vida", "life path"), ("ano pessoal", "personal year"), ("divida carmica", "karmic debt"),
    ("licoes carmicas", "karmic lessons"),
]
_PALAVRAS = {
    # signos
    "aries": "Aries", "touro": "Taurus", "gemeos": "Gemini", "cancer": "Cancer", "leao": "Leo", "virgem": "Virgo",
    "libra": "Libra", "escorpiao": "Scorpio", "sagitario": "Sagittarius", "capricornio": "Capricorn",
    "aquario": "Aquarius", "peixes": "Pisces",
    # planetas e pontos
    "sol": "Sun", "lua": "Moon", "mercurio": "Mercury", "venus": "Venus", "marte": "Mars", "jupiter": "Jupiter",
    "saturno": "Saturn", "urano": "Uranus", "netuno": "Neptune", "plutao": "Pluto", "quiron": "Chiron",
    "ascendente": "ascendant rising sign", "descendente": "descendant", "carma": "karma", "karma": "karma",
    # conceitos
    "casa": "house", "casas": "houses", "signo": "sign", "planeta": "planet", "planetas": "planets",
    "elemento": "element", "elementos": "elements", "fogo": "fire", "terra": "earth", "agua": "water", "ar": "air",
    "cardinal": "cardinal", "fixo": "fixed", "mutavel": "mutable", "aspecto": "aspect", "conjuncao": "conjunction",
    "oposicao": "opposition", "trigono": "trine", "quadratura": "square", "sextil": "sextile",
    "retrogrado": "retrograde", "transito": "transit", "sinastria": "synastry", "compatibilidade": "compatibility",
    "personalidade": "personality", "relacionamento": "relationship", "carreira": "career", "amor": "love",
    "saude": "health", "dinheiro": "money", "familia": "family", "trabalho": "work",
    # numerologia
    "alma": "soul urge", "numerologia": "numerology", "pinaculo": "pinnacle", "pinaculos": "pinnacles",
    "desafio": "challenge", "desafios": "challenges", "carmico": "karmic", "carmica": "karmic",
    "carmicos": "karmic", "carmicas": "karmic",
}
_ORDINAIS = {"1": "first", "2": "second", "3": "third", "4": "fourth", "5": "fifth", "6": "sixth", "7": "seventh",
             "8": "eighth", "9": "ninth", "10": "tenth", "11": "eleventh", "12": "twelfth"}
_SIGNOS = {"aries", "touro", "gemeos", "cancer", "leao", "virgem", "libra", "escorpiao", "sagitario", "capricornio",
           "aquario", "peixes"}
_MAX_TERMOS = 14


def sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn")


def to_english_query(query: str) -> Optional[str]:
    """Termos de astrologia e numerologia da pergunta em inglês (sem repetir); None se não houver nenhum."""
    texto = sem_acento(query)
    frases: List[str] = []
    signos: List[str] = []
    outros: List[str] = []

    def add(lista: List[str], t: str) -> None:
        if t not in frases + signos + outros:
            lista.append(t)

    for pt, en in _FRASES:
        if pt in texto:
            add(frases, en)
            texto = texto.replace(pt, " ")
    for palavra in re.findall(r"[a-z]+|\d+", texto):
        if palavra in _SIGNOS:
            add(signos, _PALAVRAS[palavra])
        elif palavra in _PALAVRAS:
            add(outros, _PALAVRAS[palavra])
        elif palavra in _ORDINAIS and any(t in ("house", "houses") for t in outros):
            add(outros, _ORDINAIS[palavra] + " house")
    # Frases e signos primeiro: em textos longos o limite cortaria justamente o que importa.
    termos = (frases + signos + outros)[:_MAX_TERMOS]
    return " ".join(termos) if termos else None
