#!/usr/bin/env python3
"""Compara a expectativa dos casos de seleção com uma ou mais rodadas de seleção.

Uso (da raiz do Ec):
  python3 -I sdd/tasks/SKILLS-TRIAGEM-20261128/comparar-casos.py <casos.json> <selecao.json> \
      [<selecao.json> ...] [--tratamento <arquivo>]

Imprime uma tabela por rodada (caso | campo | esperado | observado | estado). A ÚLTIMA rodada
informada é a que decide o exit; as anteriores são só relatadas (ex.: antes e depois).

Regras fixas por caso:
  rota              igual ao esperado.
  risco_material    mesma resposta inicial (sim/não) do esperado.
  impacto_layout    mesma resposta inicial (sim/não) do esperado.
  executor          esperado "orquestrador" (ou "executor" quando orquestrador é null);
                    observado "orquestrador" (ou "executor").
  implementador     igual ao perfil-base esperado (texto antes de ";"); null só com null.
  primaria          igual à esperada; uma de "primaria_alternativa" conta como ok (alternativa),
                    e então a primária esperada passa a ser auxiliar aceita; uma de
                    "primarias_rejeitadas" é divergência nomeada.
  auxiliares/<n>    cada auxiliar observada, fora de "transversais_ignoradas", tem de estar em
                    "auxiliares_aceitas" e ter motivo não vazio. Auxiliar aceita não escolhida
                    não é divergência (a lista é de aceitáveis, não de obrigatórias).
  bloqueio          presença igual à esperada (null x texto não vazio); se o esperado anota
                    "aceite visual bloqueado", o observado também tem de anotar. O conteúdo
                    restante é conferido pelo verificador.
  retomada          presença igual à esperada.
  caso              caso esperado ausente na rodada, ou caso a mais.

Arquivo de tratamento: uma linha por divergência da última rodada,
  <caso> | <campo> | <expectativa|mapa|seletor> | <ação>
Linhas vazias ou iniciadas por "#" são ignoradas.

Exit 0: toda divergência da última rodada tem tratamento e todo tratamento corresponde a uma
divergência dela. Exit 1: divergência sem tratamento ou tratamento sem divergência.
Exit 2: uso inválido, JSON ou tratamento malformado. Só stdlib.
"""
import json
import re
import sys
from pathlib import Path

CLASSES = {"expectativa", "mapa", "seletor"}
CAMPOS_ESPERADOS = ("rota", "risco_material", "impacto_layout", "orquestrador", "implementador",
                    "primaria", "auxiliares_aceitas", "primarias_rejeitadas", "bloqueio", "retomada")
MARCA_VISUAL = "aceite visual bloqueado"


class Entrada(Exception):
    pass


def carregar(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise Entrada(f"{path}: {exc}") from exc


def sim_nao(valor):
    if not isinstance(valor, str):
        return None
    m = re.match(r"\s*(sim|não|nao)\b", valor, re.I)
    return m[1].lower().replace("nao", "não") if m else None


def base_perfil(valor):
    if valor is None:
        return None
    return str(valor).split(";", 1)[0].strip() or None


def presente(valor):
    return isinstance(valor, str) and bool(valor.strip())


def curto(valor, n=56):
    texto = "null" if valor is None else str(valor)
    texto = " ".join(texto.split())
    return texto if len(texto) <= n else texto[: n - 1] + "…"


def comparar_caso(esp, obs, transversais):
    """Devolve [(campo, esperado, observado, divergente, nota)]."""
    linhas = []

    def add(campo, e, o, divergente, nota=""):
        linhas.append((campo, e, o, divergente, nota))

    add("rota", esp["rota"], obs.get("rota"), esp["rota"] != obs.get("rota"))
    for campo in ("risco_material", "impacto_layout"):
        e, o = sim_nao(esp[campo]), sim_nao(obs.get(campo))
        add(campo, e, o, e is None or e != o)
    exec_esp = esp["orquestrador"] if esp["orquestrador"] is not None else esp.get("executor")
    exec_obs = obs.get("orquestrador") if obs.get("orquestrador") is not None else obs.get("executor")
    add("executor", exec_esp, exec_obs, exec_esp != exec_obs)
    impl_esp, impl_obs = base_perfil(esp["implementador"]), base_perfil(obs.get("implementador"))
    add("implementador", impl_esp, impl_obs, impl_esp != impl_obs)

    prim, aceitas = obs.get("primaria"), dict(esp["auxiliares_aceitas"])
    alternativas = esp.get("primaria_alternativa") or {}
    if prim == esp["primaria"]:
        add("primaria", esp["primaria"], prim, False)
    elif prim in alternativas:
        aceitas.setdefault(esp["primaria"], "primária esperada, aceita como auxiliar na alternativa")
        add("primaria", esp["primaria"], prim, False, f"alternativa: {alternativas[prim]}")
    elif prim in esp["primarias_rejeitadas"]:
        add("primaria", esp["primaria"], prim, True, "primária rejeitada na expectativa")
    else:
        add("primaria", esp["primaria"], prim, True)

    auxiliares = obs.get("auxiliares") or {}
    if not isinstance(auxiliares, dict):
        add("auxiliares", "objeto {nome: motivo}", auxiliares, True, "formato inválido")
        auxiliares = {}
    for nome in sorted(auxiliares):
        if nome in transversais or nome == prim:
            continue
        motivo = auxiliares[nome]
        if nome not in aceitas:
            add(f"auxiliares/{nome}", "uma das aceitas", nome, True, "auxiliar fora das aceitas")
        elif not presente(motivo):
            add(f"auxiliares/{nome}", "motivo não vazio", motivo, True, "auxiliar sem motivo")
        else:
            add(f"auxiliares/{nome}", nome, nome, False)

    for campo in ("bloqueio", "retomada"):
        e, o = esp[campo], obs.get(campo)
        divergente, nota = presente(e) != presente(o), ""
        if divergente:
            nota = "esperado sem " + campo if not presente(e) else "observado sem " + campo
        elif campo == "bloqueio" and presente(e) and MARCA_VISUAL in e.lower() \
                and MARCA_VISUAL not in o.lower():
            divergente, nota = True, f"falta a anotação “{MARCA_VISUAL}”"
        add(campo, e if presente(e) else None, o if presente(o) else None, divergente, nota)
    return linhas


def comparar_rodada(casos, selecao):
    transversais = set(casos.get("transversais_ignoradas", []))
    obs_por_id = {}
    for caso in selecao.get("casos", []):
        if "id" not in caso or caso["id"] in obs_por_id:
            raise Entrada(f"seleção com caso sem id ou repetido: {caso.get('id')!r}")
        obs_por_id[caso["id"]] = caso
    resultado = []
    for caso in casos["casos"]:
        esp = caso.get("esperado", {})
        faltam = [c for c in CAMPOS_ESPERADOS if c not in esp]
        if faltam:
            raise Entrada(f"expectativa de {caso.get('id')} sem campos {faltam}")
        obs = obs_por_id.pop(caso["id"], None)
        if obs is None:
            resultado.append((caso["id"], "caso", "presente", None, True, "caso ausente na rodada"))
            continue
        for linha in comparar_caso(esp, obs, transversais):
            resultado.append((caso["id"], *linha))
    for extra in sorted(obs_por_id):
        resultado.append((extra, "caso", None, "presente", True, "caso não esperado"))
    return resultado


def carregar_tratamento(path):
    tratamentos = {}
    for n, linha in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not linha.strip() or linha.lstrip().startswith("#"):
            continue
        partes = [p.strip() for p in linha.split("|", 3)]
        if len(partes) != 4 or partes[2] not in CLASSES or not all(partes):
            raise Entrada(f"{path}:{n}: tratamento malformado (caso | campo | classe | ação): {linha!r}")
        chave = (partes[0], partes[1])
        if chave in tratamentos:
            raise Entrada(f"{path}:{n}: tratamento repetido para {chave}")
        tratamentos[chave] = (partes[2], partes[3])
    return tratamentos


def main(argv):
    args, tratamento_path = list(argv[1:]), None
    if "--tratamento" in args:
        i = args.index("--tratamento")
        if i + 1 >= len(args):
            print(__doc__, file=sys.stderr)
            return 2
        tratamento_path = args[i + 1]
        del args[i:i + 2]
    if len(args) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        casos = carregar(args[0])
        tratamentos = carregar_tratamento(tratamento_path) if tratamento_path else {}
        rodadas = [(path, comparar_rodada(casos, carregar(path))) for path in args[1:]]
    except Entrada as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2

    print(f"# Expectativa: {args[0]} ({casos.get('versao', 'sem versão')})")
    for k, (path, resultado) in enumerate(rodadas, 1):
        decide = k == len(rodadas)
        print(f"\n## Rodada {k}: {path}{' (decide o exit)' if decide else ' (só relato)'}")
        print("| Caso | Campo | Esperado | Observado | Estado |")
        print("|---|---|---|---|---|")
        for caso, campo, esp, obs, divergente, nota in resultado:
            if not divergente:
                estado = "ok" + (f" ({nota})" if nota else "")
            elif decide and (caso, campo) in tratamentos:
                classe, acao = tratamentos[(caso, campo)]
                estado = f"DIVERGENTE — tratada ({classe}): {acao}"
            else:
                estado = "DIVERGENTE" + (f" — {nota}" if nota else "")
            print(f"| {caso} | {campo} | {curto(esp)} | {curto(obs)} | {curto(estado, 160)} |")
        total = sum(1 for r in resultado if r[4])
        print(f"\nDivergências na rodada {k}: {total}")

    ultima = rodadas[-1][1]
    divergentes = {(r[0], r[1]) for r in ultima if r[4]}
    sem_tratamento = sorted(divergentes - set(tratamentos))
    sem_divergencia = sorted(set(tratamentos) - divergentes)
    print(f"\n# Última rodada: {len(divergentes)} divergências; "
          f"{len(divergentes) - len(sem_tratamento)} tratadas; {len(sem_tratamento)} sem tratamento; "
          f"{len(sem_divergencia)} tratamentos sem divergência")
    for caso, campo in sem_tratamento:
        print(f"SEM TRATAMENTO: {caso} | {campo}")
    for caso, campo in sem_divergencia:
        print(f"TRATAMENTO SEM DIVERGÊNCIA: {caso} | {campo}")
    return 1 if sem_tratamento or sem_divergencia else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
