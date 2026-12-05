"""Gera contrib-dark.svg e contrib-light.svg: o mapa de contribuições do último ano numa rampa de roxo.

Uso: python contrib.py <json da API GraphQL> <pasta de saída>
As células aparecem uma vez, da esquerda para a direita (sem loop); movimento reduzido desliga.
"""
import json, sys

dados = json.load(open(sys.argv[1]))
semanas = dados["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
total = dados["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
saida = sys.argv[2]

NIVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
TEMAS = {
    "dark": dict(zero="#2f2e2a", link="#b197fc", muted="#a8a49a"),
    "light": dict(zero="#dcd8cd", link="#6d28d9", muted="#5e5a51"),
}
OPAC = [1, 0.3, 0.55, 0.8, 1]
CEL, PASSO, X0, Y0 = 12, 15, 0, 0
W = len(semanas) * PASSO
H = 7 * PASSO + 34

for nome, c in TEMAS.items():
    cels = []
    for i, s in enumerate(semanas):
        for d in s["contributionDays"]:
            n = NIVEL[d["contributionLevel"]]
            cor = c["zero"] if n == 0 else c["link"]
            atraso = i * 12  # ms: a cascata atravessa o ano em ~0,6 s
            cels.append(
                f'<rect x="{X0 + i * PASSO}" y="{Y0 + d["weekday"] * PASSO}" width="{CEL}" height="{CEL}" '
                f'fill="{cor}" fill-opacity="{OPAC[n]}" style="animation-delay:{atraso}ms"><title>{d["date"]}: {d["contributionCount"]}</title></rect>'
            )
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{total} contributions in the last year">
<style>
rect{{animation:in .4s cubic-bezier(.22,1,.36,1) both}}
@keyframes in{{from{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{rect{{animation:none}}}}
text{{font:14px ui-monospace,SFMono-Regular,Menlo,monospace;fill:{c["muted"]}}}
</style>
{"".join(cels)}
<text x="0" y="{H - 8}">{total} contributions in the last year</text>
</svg>
'''
    open(f"{saida}/contrib-{nome}.svg", "w").write(svg)
print(total)
