AIRPORTS = {
    "GRU": "São Paulo/Guarulhos",
    "CGH": "São Paulo/Congonhas",
    "VCP": "Campinas/Viracopos",

    "MCZ": "Maceió",
    "FOR": "Fortaleza",
    "REC": "Recife",
    "SSA": "Salvador",
    "BSB": "Brasília",
    "CNF": "Belo Horizonte",
    "GIG": "Rio de Janeiro/Galeão",
    "SDU": "Rio de Janeiro/Santos Dumont",
    "POA": "Porto Alegre",
    "CWB": "Curitiba",
    "FLN": "Florianópolis",
    "BEL": "Belém",
    "MAO": "Manaus",
    "NAT": "Natal",
    "JPA": "João Pessoa",
    "AJU": "Aracaju",
    "THE": "Teresina",
    "SLZ": "São Luís",
    "PVH": "Porto Velho",
    "RIO": "Rio de Janeiro"
}


def airport_name(code: str | None) -> str:
    if not code:
        return "Desconhecido"

    code = code.upper()

    return AIRPORTS.get(code, code)