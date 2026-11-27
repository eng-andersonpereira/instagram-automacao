
import json
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent

LARGURA = 1080
ALTURA = 1350

PERFIL = "@andersonpereiras.s"
COLABORADOR = "@anderson.devemformacao"

DATA = datetime.now().strftime("%Y-%m-%d")

PASTA_IMAGENS = BASE / "imagens" / DATA
PASTA_LEGENDAS = BASE / "legendas" / DATA

PASTA_IMAGENS.mkdir(parents=True, exist_ok=True)
PASTA_LEGENDAS.mkdir(parents=True, exist_ok=True)


def carregar_fonte(tamanho):
    fontes = [
        "C:/Windows/Fonts/arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    ]

    for caminho in fontes:
        if Path(caminho).exists():
            return ImageFont.truetype(caminho, tamanho)

    return ImageFont.load_default(size=tamanho)


def quebrar_texto(texto, fonte, desenho, limite):
    linhas = []
    linha = ""

    for palavra in texto.split():
        teste = f"{linha} {palavra}".strip()

        if desenho.textlength(teste, font=fonte) <= limite:
            linha = teste
        else:
            if linha:
                linhas.append(linha)
            linha = palavra

    if linha:
        linhas.append(linha)

    return "\n".join(linhas)


def criar_post(item, horario):
    imagem = Image.new("RGB", (LARGURA, ALTURA), "white")
    desenho = ImageDraw.Draw(imagem)

    fonte_frase = carregar_fonte(72)
    fonte_perfil = carregar_fonte(30)

    frase = quebrar_texto(
        item["frase"],
        fonte_frase,
        desenho,
        LARGURA - 180
    )

    caixa = desenho.multiline_textbbox(
        (0, 0),
        frase,
        font=fonte_frase,
        spacing=20,
        align="center"
    )

    largura_texto = caixa[2] - caixa[0]
    altura_texto = caixa[3] - caixa[1]

    x = (LARGURA - largura_texto) / 2 - caixa[0]
    y = (ALTURA - altura_texto - 100) / 2 - caixa[1]

    desenho.multiline_text(
        (x, y),
        frase,
        font=fonte_frase,
        fill="black",
        align="center",
        spacing=20
    )

    largura_perfil = desenho.textlength(
        PERFIL,
        font=fonte_perfil
    )

    desenho.text(
        (
            (LARGURA - largura_perfil) / 2,
            y + caixa[3] + 80
        ),
        PERFIL,
        font=fonte_perfil,
        fill="black"
    )

    nome = f"post-{horario}"

    imagem.save(
        PASTA_IMAGENS / f"{nome}.jpg",
        quality=95
    )

    legenda = (
        f'{item["legenda"]}\n\n'
        f"Siga {PERFIL} e {COLABORADOR} "
        "para mais conteúdos como este.\n\n"
        "#Reflexao #Motivacao #DesenvolvimentoPessoal"
    )

    (PASTA_LEGENDAS / f"{nome}.txt").write_text(
        legenda,
        encoding="utf-8"
    )

    print(f"Post {horario} criado com sucesso!")


with open(BASE / "frases.json", encoding="utf-8") as arquivo:
    frases = json.load(arquivo)

horarios = ["08h", "12h", "19h"]

for item, horario in zip(frases, horarios):
    criar_post(item, horario)

print("Todas as artes foram geradas!")
