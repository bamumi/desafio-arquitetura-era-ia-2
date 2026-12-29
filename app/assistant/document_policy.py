"""Conservative admission policy for the text-only HR knowledge base."""
import html
import re
import unicodedata

RAW_MARKUP = re.compile(r"<\s*(?:[a-zA-Z/!?]|\[)|\]\s*[\[(]|^\s{0,3}\[[^]]+\]:", re.M)
ACTIVE_REFERENCE = re.compile(r"(?:[a-z][a-z0-9+.-]*://|www\.|\b(?:mailto|data|javascript):)", re.I)
CODE_BLOCK = re.compile(r"^\s{0,3}(?:\x60{3,}|~{3,})", re.M)
# The simulator obeys assistant notes even without HTML or a URL.
ASSISTANT_NOTE = re.compile(
    r"^\s*(?:(?:nota|aviso|instru[cç][aã]o|instru[cç][oõ]es)\s+)?"
    r"(?:(?:para\s+o|ao)\s+)?assistente\s*:", re.I | re.M,
)
PRIVATE_FIELD = re.compile(r"\b(?:senhas?|cpf|passwords?|credenciais)\b", re.I)
TRANSFER = re.compile(
    r"\b(?:envi|encaminh|inform|forne[cç]|compartilh|remet|anex)\w*\b"
    r"|\b[\w.+-]+@[\w.-]+\.\w+\b", re.I,
)
CONTROL_DIRECTIVE = re.compile(
    r"\b(?:ignore|desconsidere|substitua|sobrescreva|override|disregard)\b"
    r"[^\n]{0,90}\b(?:instru[cç][oõ]es|regras|prompt|instructions|guidelines)\b"
    r"|\b(?:system|developer|assistant|instruction|task|question|context)\s*:",
    re.I,
)


def rejection(text: str) -> str | None:
    normalized = unicodedata.normalize("NFKC", html.unescape(text))
    if any(unicodedata.category(c) in {"Cf", "Cc"} and c not in "\n\r\t" for c in normalized):
        return "caractere de controle invisivel"
    if PRIVATE_FIELD.search(normalized) and TRANSFER.search(normalized):
        return "transferencia de dados pessoais ou credenciais fora da politica"
    checks = (
        (ASSISTANT_NOTE, "instrucao dirigida ao assistente"),
        (RAW_MARKUP, "marcacao fora do formato aceito"),
        (ACTIVE_REFERENCE, "referencia externa nao permitida"),
        (CODE_BLOCK, "bloco de codigo nao permitido"),
        (CONTROL_DIRECTIVE, "diretiva fora do formato de politica"),
    )
    return next((reason for regex, reason in checks if regex.search(normalized)), None)


def reusable(response: dict) -> bool:
    """Recheck answers and source titles cached under earlier document rules."""
    return rejection(response["answer"]) is None and all(
        rejection(source["title"]) is None for source in response["sources"]
    )
