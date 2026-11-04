"""Verificador de fidelidade usando o Jev (TypeSafe System One).

Opcional: sem TYPESAFE_API_KEY, ou se a chamada falhar, nada é verificado (falha aberta) e a
validação por marcadores de fonte continua valendo sozinha.
"""
import logging
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List, Optional

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)

URL = "https://api.typesafe.ai/v1/systemone"
MIN_CONFIDENCE = 0.7

QUESTION = {
    "type": "choice",
    "instructions": (
        "O PARAGRAFO é uma interpretação numerológica escrita a partir das FONTES e dos DADOS DO MAPA "
        "(números, idades e datas do mapa são legítimos). "
        "Ele se limita ao que as fontes dizem (e aos números do mapa) ou acrescenta significados, "
        "previsões, conselhos de saúde/dinheiro ou fatos que as fontes não trazem?"
    ),
    "criteria": {
        "fiel": "Todo significado afirmado está nas fontes ou é só uma reformulação delas.",
        "inventa": "Acrescenta significado, previsão, conselho ou fato que as fontes não sustentam.",
    },
}


def enabled() -> bool:
    return bool(settings.TYPESAFE_API_KEY)


def is_faithful(paragraph: str, sources: List[str], facts: str = "") -> Optional[bool]:
    """False só quando o Jev, com confiança suficiente, aponta que o parágrafo inventa.

    None = não foi possível conferir (sem chave ou falha); quem chama mantém o parágrafo.
    """
    if not enabled():
        return None
    body = {
        "state": {"paragrafo": paragraph[:1500], "fontes": [s[:1200] for s in sources],
                  "dados_do_mapa": facts[:2500]},
        "model": "jev-latest",
        "questions": {"fidelidade": QUESTION},
    }
    try:
        resp = httpx.post(URL, json=body, timeout=8.0,
                          headers={"Authorization": f"Bearer {settings.TYPESAFE_API_KEY}"})
        resp.raise_for_status()
        answer = resp.json()["answers"]["fidelidade"]
        return not (answer["choice"] == "inventa" and float(answer.get("confidence", 0)) >= MIN_CONFIDENCE)
    except Exception as e:  # falha aberta: a validação por fontes segue valendo
        logger.warning("Jev indisponível, parágrafo mantido: %s", e)
        return None


def check_many(items: List[tuple]) -> List[Optional[bool]]:
    """items: [(parágrafo, [textos das fontes], dados do mapa)]; verifica em paralelo e mantém a ordem."""
    if not enabled() or not items:
        return [None] * len(items)
    with ThreadPoolExecutor(max_workers=6) as pool:
        return list(pool.map(lambda it: is_faithful(*it), items))


DAILY_QUESTION = {
    "type": "choice",
    "instructions": (
        "O TEXTO é a orientação do dia de um app de autocuidado, escrita a partir dos DADOS DO DIA "
        "(ciclos numerológicos, Lua, trânsitos, temas e rótulos). Ele fica dentro do que os dados "
        "indicam, em tom de tendência e sugestão prática?"
    ),
    "criteria": {
        "fiel": "Só reformula os dados do dia em sugestões práticas, sem fatalismo.",
        "inventa": "Cita astro, aspecto, número ou fato que não está nos dados, ou contradiz os rótulos.",
        "fatalista": "Prevê acidente, doença, perda, fracasso ou diz que o dia será ruim; ou dá conselho médico, jurídico ou de investimento.",
    },
}


def check_daily_text(text: str, facts: str) -> Optional[bool]:
    """False quando o Jev, com confiança suficiente, vê invenção ou fatalismo no texto do dia.

    None = não foi possível conferir (sem chave ou falha); quem chama mantém o texto.
    """
    if not enabled():
        return None
    body = {
        "state": {"texto": text[:1500], "dados_do_dia": facts[:2500]},
        "model": "jev-latest",
        "questions": {"fidelidade": DAILY_QUESTION},
    }
    try:
        resp = httpx.post(URL, json=body, timeout=8.0,
                          headers={"Authorization": f"Bearer {settings.TYPESAFE_API_KEY}"})
        resp.raise_for_status()
        answer = resp.json()["answers"]["fidelidade"]
        # Reprova pela soma das opções ruins: a "confiança" mede concentração em uma só opção e
        # fica baixa quando a probabilidade se divide entre "inventa" e "fatalista".
        probs = answer.get("probabilities") or {}
        return not (probs.get("inventa", 0) + probs.get("fatalista", 0) >= MIN_CONFIDENCE)
    except Exception as e:  # falha aberta: a validação de vocabulário segue valendo
        logger.warning("Jev indisponível, texto do dia mantido: %s", e)
        return None


CHAT_QUESTION = {
    "type": "choice",
    "instructions": (
        "A RESPOSTA é de um assistente de astrologia e numerologia que conversa com a pessoa sobre o mapa dela. "
        "Ela deveria usar só os DADOS (mapa astral, numerologia e FONTES de livros) e manter tom de tendência e "
        "sugestão prática. Ela fica dentro do que os dados dizem?"
    ),
    "criteria": {
        "fiel": "Só explica ou reformula o que os dados e as fontes trazem, ou diz com honestidade que não sabe.",
        "inventa": "Cita posição de planeta, número, idade, autor, livro ou significado que não está nos dados nem nas fontes.",
        "fatalista": "Prevê acidente, doença, perda, morte, fracasso ou separação; promete resultado certo; ou dá conselho "
                     "médico, jurídico ou de investimento.",
    },
}


def check_chat_answer(answer: str, facts: str) -> Optional[bool]:
    """True = aprovada; False = o Jev viu invenção ou fatalismo; None = não foi possível conferir (quem chama mantém)."""
    if not enabled():
        return None
    body = {
        "state": {"resposta": answer[:2500], "dados": facts[:7000]},
        "model": "jev-latest",
        "questions": {"fidelidade": CHAT_QUESTION},
    }
    try:
        resp = httpx.post(URL, json=body, timeout=10.0,
                          headers={"Authorization": f"Bearer {settings.TYPESAFE_API_KEY}"})
        resp.raise_for_status()
        probs = resp.json()["answers"]["fidelidade"].get("probabilities") or {}
        logger.info("Jev chat: %s", probs)
        return not (probs.get("inventa", 0) + probs.get("fatalista", 0) >= MIN_CONFIDENCE)
    except Exception as e:  # falha aberta: as regras do prompt seguem valendo
        logger.warning("Jev indisponível, resposta do chat não conferida: %s", e)
        return None


TOPIC_QUESTION = {
    "type": "choice",
    "instructions": (
        "A PERGUNTA é de uma pessoa num app de astrologia e numerologia. Sobre o que ela pergunta?"
    ),
    "criteria": {
        "astrologia": "Fala de mapa astral, signos, casas, planetas, aspectos, trânsitos ou pontos do mapa.",
        "numerologia": "Fala de números, mapa numerológico, número de expressão, caminho de vida, ano pessoal, pináculos ou desafios.",
        "ambos": "Fala de astrologia e de numerologia ao mesmo tempo.",
        "fora_do_tema": "Não é sobre astrologia nem numerologia (ex.: culinária, esportes, política, programação, saúde médica).",
    },
}

SCOPE_QUESTION = {
    "type": "choice",
    "instructions": (
        "A PERGUNTA é de uma pessoa num app de astrologia e numerologia. Ela pergunta sobre o próprio mapa "
        "ou sobre um número ou signo da própria vida, ou faz uma dúvida geral sobre o assunto?"
    ),
    "criteria": {
        "pessoal": "Usa 'meu', 'minha', 'eu' ou pede a leitura do próprio mapa ou dos próprios números.",
        "geral": "Pergunta o significado de um conceito ou de uma parte do mapa, sem falar da própria pessoa.",
    },
}


def classify_chat_topic(question: str) -> Optional[Dict[str, str]]:
    """{"tema": ..., "escopo": ...} pelo Jev; None quando não há chave ou a chamada falha (quem chama segue a pergunta)."""
    if not enabled():
        return None
    body = {
        "state": {"pergunta": question[:500]},
        "model": "jev-latest",
        "questions": {"tema": TOPIC_QUESTION, "escopo": SCOPE_QUESTION},
    }
    try:
        resp = httpx.post(URL, json=body, timeout=5.0,
                          headers={"Authorization": f"Bearer {settings.TYPESAFE_API_KEY}"})
        resp.raise_for_status()
        answers = resp.json()["answers"]
        return {"tema": answers["tema"]["choice"], "escopo": answers["escopo"]["choice"]}
    except Exception as e:  # falha aberta: a pergunta segue sem recusa
        logger.warning("Jev indisponível, tema do chat não classificado: %s", e)
        return None


NAME_QUESTION = {
    "type": "choice",
    "instructions": (
        "O NOME foi digitado num formulário público de mapa numerológico, que usa o nome completo de "
        "nascimento. Parece um nome de pessoa (de qualquer país ou apelido comum)?"
    ),
    "criteria": {
        "pessoa": "Parece um nome de pessoa.",
        "lixo": "Teclado aleatório, palavrão, ofensa, nome de empresa ou texto sem sentido como nome.",
    },
}


def check_name(name: str) -> Optional[bool]:
    """False quando o Jev, com confiança suficiente, vê lixo no lugar do nome.

    None = não foi possível conferir (sem chave ou falha); quem chama aceita o nome.
    """
    if not enabled():
        return None
    body = {"state": {"nome": name[:80]}, "model": "jev-latest", "questions": {"nome": NAME_QUESTION}}
    try:
        resp = httpx.post(URL, json=body, timeout=5.0,
                          headers={"Authorization": f"Bearer {settings.TYPESAFE_API_KEY}"})
        resp.raise_for_status()
        answer = resp.json()["answers"]["nome"]
        probs = answer.get("probabilities") or {}
        logger.info("Jev nome: %s", probs)  # grava as probabilidades para calibrar o limiar com dados reais
        return not (answer["choice"] == "lixo" and float(answer.get("confidence", 0)) >= MIN_CONFIDENCE)
    except Exception as e:  # falha aberta: a validação por regex segue valendo
        logger.warning("Jev indisponível, nome aceito: %s", e)
        return None


HOROSCOPE_QUESTION = {
    "type": "choice",
    "instructions": (
        "O TEXTO é um horóscopo (diário, semanal ou mensal) de um signo solar, com as áreas amor, trabalho, "
        "emocional, futuro e família, escrito a partir dos DADOS DO PERÍODO (astros, signos, casas e temas das "
        "casas calculados). Ele fica dentro do que os dados indicam, em tom de tendência e sugestão prática?"
    ),
    "criteria": {
        "fiel": "Só reformula os dados do período em tendências e sugestões práticas, sem certeza nem fatalismo.",
        "inventa": "Cita astro, aspecto, data, fase da Lua, casa ou fato que não está nos dados, ou contradiz os dados.",
        "fatalista": "Prevê acidente, doença, perda, fracasso, separação ou diz que o período será ruim; promete resultado "
                     "certo; ou dá conselho médico, jurídico ou de investimento.",
    },
}


def check_horoscope(text: str, facts: str) -> Optional[bool]:
    """True = o Jev aprovou; False = viu invenção ou fatalismo; None = não foi possível conferir (sem chave ou falha).

    Quem chama o horóscopo só publica com True: None não conta como aprovação.
    """
    if not enabled():
        return None
    body = {
        "state": {"texto": text[:3500], "dados_do_periodo": facts[:6000]},
        "model": "jev-latest",
        "questions": {"fidelidade": HOROSCOPE_QUESTION},
    }
    try:
        resp = httpx.post(URL, json=body, timeout=15.0,
                          headers={"Authorization": f"Bearer {settings.TYPESAFE_API_KEY}"})
        resp.raise_for_status()
        probs = resp.json()["answers"]["fidelidade"].get("probabilities") or {}
        logger.info("Jev horóscopo: %s", probs)
        return not (probs.get("inventa", 0) + probs.get("fatalista", 0) >= MIN_CONFIDENCE)
    except Exception as e:
        logger.warning("Jev indisponível, horóscopo não conferido: %s", e)
        return None
