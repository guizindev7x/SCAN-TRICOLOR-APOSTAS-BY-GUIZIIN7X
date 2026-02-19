import os
import subprocess
import sys
import time

BASE = "/sdcard"

NOMES_SUSPEITOS = [
    "xit", "painel", "holograma", "modmenu",
    "menu", "inject", "cheat", "hack"
]

# .zip entra somente pelo nome do arquivo
EXT_SUSPEITAS = [
    ".hs", ".lua", ".js", ".sh", ".dex", ".so", ".zip"
]

TEXTOS_SUSPEITOS = [
    b"https://www.mediafire.com/",
    b"http://www.mediafire.com/"
]

DOC_EXTENSOES = [
    ".txt", ".log", ".md", ".csv",
    ".json", ".xml",
    ".html", ".htm",
    ".ini", ".cfg", ".conf",
    ".yml", ".yaml",
    ".rtf",
    ".doc", ".docx",
    ".odt",
    ".pdf"
]

# arquivos modificados nas últimas 24 horas
TEMPO_RECENTE = 24 * 60 * 60

# CORES
R = "\033[31m"
G = "\033[32m"
Y = "\033[33m"
C = "\033[36m"
W = "\033[37m"
B = "\033[1m"
X = "\033[0m"

total = 0

resultados = {
    "nome": [],
    "ext": [],
    "mediafire": [],
    "recentes": []
}


def clear():
    os.system("clear")


def banner():
    clear()
    print(C + "╔══════════════════════════════════════════════╗")
    print(C + "║" + B + "   DETECTOR -- BY GUIZIIN7X | TRICOLOR APOSTAS   " + C + "║")
    print(C + "╚══════════════════════════════════════════════╝" + X)
    print(W + " Painel de varredura local - Screen Share\n" + X)


def verificar_root():
    caminhos = [
        "/system/bin/su",
        "/system/xbin/su",
        "/sbin/su",
        "/data/adb/magisk"
    ]
    for p in caminhos:
        if os.path.exists(p):
            return True
    return False


def verificar_vpn():
    try:
        out = subprocess.check_output(["ip", "addr"], text=True)
        return ("tun0" in out) or ("wg0" in out)
    except:
        return False


def barra(qtd):
    blocos = qtd % 20
    return "█" * blocos + "░" * (20 - blocos)


def menu_resultados():
    clear()
    print(C + "╔══════════════════════════════════════╗")
    print(C + "║" + B + "      SCAN CONCLUÍDA COM SUCESSO      " + C + "║")
    print(C + "╚══════════════════════════════════════╝" + X)

    print("\n" + B + "Deseja ver qual resultado?\n" + X)

    print(G + " [1] Arquivos com nome suspeito")
    print(G + " [2] Arquivos com extensão suspeita (.zip, .lua, etc)")
    print(G + " [3] Documentos com link MediaFire")
    print(G + " [4] Arquivos modificados recentemente")
    print(C + " [5] Resumo geral")
    print(R + " [0] Sair\n" + X)

    op = input(Y + "Escolha uma opção: " + X)

    if op == "1":
        listar("nome")

    elif op == "2":
        listar("ext")

    elif op == "3":
        listar("mediafire")

    elif op == "4":
        listar("recentes")

    elif op == "5":
        resumo()

    else:
        print("\nSaindo...\n")


def listar(tipo):
    clear()

    titulos = {
        "nome": "ARQUIVOS COM NOME SUSPEITO",
        "ext": "ARQUIVOS COM EXTENSÃO SUSPEITA",
        "mediafire": "DOCUMENTOS COM LINK MEDIAFIRE",
        "recentes": "ARQUIVOS MODIFICADOS RECENTEMENTE"
    }

    print(C + "╔══════════════════════════════════════╗")
    print(C + "║" + B + f"  {titulos[tipo].center(34)}" + C + "║")
    print(C + "╚══════════════════════════════════════╝" + X + "\n")

    lista = resultados[tipo]

    if not lista:
        print(G + "Nenhum resultado encontrado.\n" + X)
    else:
        for arq in lista:
            print(R + "[!]" + X, W + arq + X)

    input("\nPressione ENTER para voltar...")
    menu_resultados()


def resumo():
    clear()

    root_status = verificar_root()
    vpn_status = verificar_vpn()

    print(C + "╔═══════════════ RESUMO FINAL ═══════════════╗" + X)

    print("\n Total de arquivos verificados :", Y, total, X)
    print(" Nome suspeito encontrados     :", Y, len(resultados["nome"]), X)
    print(" Extensões suspeitas           :", Y, len(resultados["ext"]), X)
    print(" Links MediaFire               :", Y, len(resultados["mediafire"]), X)
    print(" Modificados recentemente      :", Y, len(resultados["recentes"]), X)

    print("\n ROOT :", (R + "DETECTADO" if root_status else G + "NÃO DETECTADO"), X)
    print(" VPN  :", (Y + "ATIVA" if vpn_status else G + "NÃO DETECTADA"), X)

    input("\nPressione ENTER para voltar...")
    menu_resultados()


# ---------------------- INICIO ----------------------

banner()

print(R + B + "⚠ AGUARDE! Estou fazendo uma varredura completa.")
print("Isso pode demorar bastante se houver muitos arquivos no aparelho!\n" + X)
time.sleep(2)

print(C + "[*] Iniciando varredura..." + X)
time.sleep(0.5)

for root, dirs, files in os.walk(BASE):
    for f in files:

        total += 1
        caminho = os.path.join(root, f)
        nome = f.lower()

        sys.stdout.write(
            "\r" + C + " Scan " + X +
            "[" + G + barra(total) + X + "] " +
            Y + str(total) + X + " arquivos"
        )
        sys.stdout.flush()

        # nome suspeito
        for n in NOMES_SUSPEITOS:
            if n in nome:
                resultados["nome"].append(caminho)
                break

        # extensão suspeita (inclui .zip)
        for e in EXT_SUSPEITAS:
            if nome.endswith(e):
                resultados["ext"].append(caminho)
                break

        # arquivos modificados recentemente
        try:
            mtime = os.path.getmtime(caminho)
            if time.time() - mtime <= TEMPO_RECENTE:
                resultados["recentes"].append(caminho)
        except:
            pass

        # somente documentos para MediaFire
        try:
            if any(nome.endswith(ext) for ext in DOC_EXTENSOES):
                if os.path.getsize(caminho) <= 5 * 1024 * 1024:
                    with open(caminho, "rb") as arq:
                        data = arq.read().lower()

                        for link in TEXTOS_SUSPEITOS:
                            if link in data:
                                resultados["mediafire"].append(caminho)
                                break
        except:
            pass

menu_resultados()