"""`discourse` layer: three-section plain-language report."""

from __future__ import annotations

from .models import Formula, Observation, StabilityReport, Suggestion
from .predict import predict_stability
from .resolve import IngredientDatabase, load_database

_DISCLAIMER = (
    "Aviso: este relatorio e uma analise computacional auditavel. Nao e "
    "prescricao medica, nao garante seguranca e nao substitui teste "
    "experimental (challenge test, estabilidade, PatchTest)."
)


def _fmt_pct(pct: float) -> str:
    return f"{pct:g}%"


def build_report(
    formula: Formula,
    observations: list[Observation] | None = None,
    stability: StabilityReport | None = None,
    suggestions: list[Suggestion] | None = None,
    *,
    db: IngredientDatabase | None = None,
) -> str:
    database = db or load_database()
    if observations is None:
        from .observe import observe_formula

        observations = observe_formula(formula, db=database)
    if stability is None:
        stability = predict_stability(formula, db=database)

    lines: list[str] = []
    lines.append(f"# Relatorio Xenoblx — {formula.name}")
    lines.append("")
    lines.append(_DISCLAIMER)
    lines.append("")

    lines.append("## O que foi visto")
    lines.append("")
    lines.append(f"Formula com {len(formula.components)} componente(s), total de {_fmt_pct(formula.total_pct)}.")
    if formula.ph is not None:
        lines.append(f"pH declarado: {formula.ph:g}.")
    for comp in formula.components:
        ing = database.get(comp.inci)
        category = ing.category if ing else "desconhecida"
        source = ing.source.value if ing else "unresolved"
        lines.append(
            f"- {comp.inci} — {_fmt_pct(comp.pct)} (fase {comp.phase}, categoria: {category}, fonte: {source})"
        )
    lines.append("")
    lines.append(
        f"Estabilidade estimada: modelo `{stability.model}` v{stability.model_version}, "
        f"risco {stability.risk} (confianca {stability.confidence:.0%})."
    )
    lines.append("")

    lines.append("## O que esperavamos")
    lines.append("")
    lines.append(
        "Esperavamos que cada ingrediente estivesse dentro da faixa de uso tipica, "
        "que o pH respeitasse as faixas de estabilidade dos ativos e que nenhuma "
        "regra de incompatibilidade fosse acionada."
    )
    if not observations:
        lines.append("")
        lines.append("Nenhuma regra foi acionada: a formula nao viola as regras carregadas.")
    else:
        lines.append("")
        for obs in observations:
            lines.append(
                f"- [{obs.severity.value.upper()}] {obs.message} "
                f"(regra {obs.rule_id}, confianca {obs.confidence:.0%}, fonte: {obs.source})"
            )
    lines.append("")

    lines.append("## Onde discordam")
    lines.append("")
    if observations:
        lines.append(
            "Os pontos abaixo sao divergencias entre a formula e as regras — cada um "
            "explicavel em uma frase, com a regra responsavel."
        )
        lines.append("")
        for obs in observations:
            why = obs.rationale or obs.message
            lines.append(f"- **{obs.rule_id}:** {why}")
    else:
        lines.append("Nenhuma divergencia entre a formula e as regras carregadas.")
    lines.append("")

    if suggestions:
        lines.append("## Sugestoes probabilisticas (baixa confianca)")
        lines.append("")
        lines.append("Estas nao sao fatos auditaveis; sao hipoteses de modelo separadas das regras.")
        lines.append("")
        for sug in suggestions:
            lines.append(f"- ({sug.confidence:.0%}) {sug.suggestion}")
        lines.append("")

    lines.append("## Limitacoes e confianca")
    lines.append("")
    lines.append(f"- Modelo de estabilidade: `{stability.model}` v{stability.model_version}.")
    for lim in stability.limitations:
        lines.append(f"- {lim}")
    lines.append(f"- {stability.disclaimer}")
    lines.append("")
    return "\n".join(lines)
