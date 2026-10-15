"""Dívidas cármicas (13/4, 14/5, 16/7 e 19/1): o que a obra diz, onde aparecem no mapa e a interpretação por IA.

A interpretação segue o mesmo trilho da história do mapa: só as fontes citadas, parágrafo a parágrafo validado,
guardada no banco com o hash do que usou.
"""
import hashlib
import json
from functools import lru_cache
from typing import Callable, Dict, List, Optional

from app.services import numerology_ai as ai
from app.services.numerology_report import DOCS_DIR, _cite, vibration_blocks

KARMA_PATH = DOCS_DIR / "sintese_dividas_carmicas.json"
DEBTS = (13, 14, 16, 19)
# campo do mapa -> nome com que a pessoa conhece o número
ORIGINS = (("life_path", "Caminho do Destino"), ("destiny", "Expressão"),
           ("soul", "Motivação"), ("personality", "Eu Íntimo"))

TASK = (
    "Escreva só a interpretação da DÍVIDA CÁRMICA {fracao} desta pessoa: o que ela significa segundo as fontes, em qual(is) "
    "número(s) do mapa ela aparece (veja DADOS DO MAPA) e o que isso sugere, a lição a aprender e o que ajuda a quitá-la. "
    "Fale em tom de convite, não de culpa. Não afirme fatos da vida passada da pessoa: diga \"segundo a obra\". "
    "Use também a vibração do número reduzido ({reduzido}) para dizer como a dívida se mostra no dia a dia."
)


@lru_cache(maxsize=1)
def load_karma() -> Dict:
    with open(KARMA_PATH, encoding="utf-8") as f:
        return json.load(f)


def reduced(number: int) -> int:
    """13 -> 4, 14 -> 5, 16 -> 7, 19 -> 1 (10 -> 1)."""
    while number > 9:
        number = sum(int(d) for d in str(number))
    return number


def fraction(number: int) -> str:
    return load_karma()["dividas"][str(number)]["fracao"]


def origins(unified_map: Dict, number: int) -> List[str]:
    """Em quais números do mapa o total antes da redução é a dívida (inclui o dia de nascimento)."""
    found = [label for key, label in ORIGINS if unified_map[key]["raw_total"] == number]
    if unified_map["life_path"].get("day") == number:
        found.append("Dia do nascimento")
    return found


def debts_of(unified_map: Dict) -> List[int]:
    return sorted({n for n in unified_map.get("karmic_debts", []) if n in DEBTS})


def concept_block() -> Dict:
    karma = load_karma()
    return {"titulo": "O que é a dívida cármica", "texto": karma["conceito"]["texto"],
            "fonte": _cite(karma["conceito"]["paginas"], karma["fonte"])}


def debt_blocks(number: int) -> List[Dict]:
    """O que a obra diz de cada dívida, com a página citada (mostrado sem gastar IA)."""
    karma = load_karma()
    debt = karma["dividas"][str(number)]
    source = karma["fonte"]
    blocks = [
        {"titulo": f"Dívida {debt['fracao']}: {debt['tema']}", "texto": debt["texto"], "fonte": _cite(debt["paginas"], source)},
        {"titulo": "A lição", "texto": debt["licao"], "fonte": _cite(debt["paginas"], source)},
    ]
    if debt.get("aniversario"):
        blocks.append({"titulo": "Se ela vem no aniversário", "texto": debt["aniversario"]["texto"],
                       "fonte": _cite(debt["aniversario"]["paginas"], source)})
    return blocks


def debt_sources(number: int) -> List[Dict]:
    """Trechos citáveis da dívida (formato das fontes de numerology_ai): a obra e a vibração do número reduzido."""
    blocks = [concept_block(), *debt_blocks(number), *(b for b in vibration_blocks(reduced(number)) if b.get("fonte"))]
    sources = []
    for block in blocks:
        fonte = block["fonte"]
        sources.append({
            "id": f"F{len(sources) + 1}",
            "secao": "karma",
            "chave": hashlib.sha1(block["texto"].encode()).hexdigest()[:12],
            "contexto": block["titulo"],
            "texto": block["texto"],
            "citacao": f"{ai.short_author(fonte['autor'])}, {fonte['paginas']}",
            "obra": fonte["obra"],
        })
    return sources


def part_for(number: int) -> ai.Part:
    return ai.Part(id=f"karma{number}", titulo=f"Dívida cármica {fraction(number)}", secao="karma", fontes=("karma",),
                   tarefa=TASK.format(fracao=fraction(number), reduzido=reduced(number)), idade=False)


def facts(unified_map: Dict, name: str, birth_date: str, number: int) -> str:
    where = origins(unified_map, number)
    return (f"Nome: {name}; nascimento: {birth_date}.\n"
            f"Dívida cármica {fraction(number)}: o total {number} aparece em: {', '.join(where)}.\n"
            f"Números: Motivação {unified_map['soul']['number']}, Eu Íntimo {unified_map['personality']['number']}, "
            f"Expressão {unified_map['destiny']['number']}, Caminho do Destino {unified_map['life_path']['number']}.")


def input_hash(unified_map: Dict, name: str, birth_date: str, number: int) -> str:
    return ai.input_hash(part_for(number), facts(unified_map, name, birth_date, number), debt_sources(number), [])


def interpret(unified_map: Dict, name: str, birth_date: str, number: int, generate: Callable[..., str],
              check_many: Optional[Callable] = None) -> Dict:
    """Escreve a interpretação de uma dívida; levanta ValueError se a IA não trouxer fonte suficiente."""
    part = part_for(number)
    result = ai.write_part(part, {}, debt_sources(number), [], generate, check_many,
                           facts=facts(unified_map, name, birth_date, number))
    return {**result, "input_hash": input_hash(unified_map, name, birth_date, number)}
