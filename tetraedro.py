import random
import time
from array import array

import matplotlib.pyplot as plt


# ---------- Tetraedro ----------


VERTICES = {"A": (1, 1, 1), "C": (-1, 1, -1), "G": (1, -1, -1), "T": (-1, -1, 1)}


# ---------- Leitura do arquivo ----------


def lerSequencia(nome_arquivo):
    with open(nome_arquivo) as arquivo:
        linhas = [linha.strip().upper() for linha in arquivo if not linha.startswith(">")]
    return "".join(b for b in "".join(linhas) if b in VERTICES)


# ---------- Jogo do caos ----------


def jogoDoCaos(seq):
    x, y, z = array("d"), array("d"), array("d")
    px = py = pz = 0.0
    for base in seq:
        vx, vy, vz = VERTICES[base]
        px, py, pz = (px + vx) / 2, (py + vy) / 2, (pz + vz) / 2
        x.append(px)
        y.append(py)
        z.append(pz)
    return x, y, z


# ---------- Leitura de um ponto ----------


def verticeMaisProximo(px, py, pz):
    distancias = {b: (px - vx) ** 2 + (py - vy) ** 2 + (pz - vz) ** 2
                  for b, (vx, vy, vz) in VERTICES.items()}
    return min(distancias, key=distancias.get)



def ultimasBases(px, py, pz, k):
    palavra = ""
    for _ in range(k):
        base = verticeMaisProximo(px, py, pz)
        vx, vy, vz = VERTICES[base]
        px, py, pz = 2 * px - vx, 2 * py - vy, 2 * pz - vz
        palavra = base + palavra
    return palavra


# ---------- Contagem por região ----------


def contarPalavras(seq, k):
    contagem = {}
    for i in range(len(seq) - k + 1):
        palavra = seq[i:i + k]
        contagem[palavra] = contagem.get(palavra, 0) + 1
    return contagem



def esperado(palavra, frequencia, total):
    e = total
    for base in palavra:
        e *= frequencia[base]
    return e


# ---------- Gráfico ----------

# Arestas do tetraedro e nome de cada vértice
def desenharTetraedro(ax):
    bases = list(VERTICES)
    for i in range(4):
        for j in range(i + 1, 4):
            a, b = VERTICES[bases[i]], VERTICES[bases[j]]
            ax.plot([a[0], b[0]], [a[1], b[1]], [a[2], b[2]], color="gray", lw=0.8)
    for base, (vx, vy, vz) in VERTICES.items():
        ax.text(vx * 1.15, vy * 1.15, vz * 1.15, base, fontsize=12, fontweight="bold")
    ax.set_xlim(-1, 1)
    ax.set_ylim(-1, 1)
    ax.set_zlim(-1, 1)
    ax.set_box_aspect((1, 1, 1), zoom=0.85)
    ax.set_axis_off()
    ax.view_init(elev=20, azim=-32)


# Três vistas: os primeiros passos, a sequência inteira e a mesma sequência embaralhada
def desenhar(seq, pontos, pontosEmbaralhada):
    fig = plt.figure("Jogo do caos no tetraedro", figsize=(15, 5.5))

    ax = fig.add_subplot(1, 3, 1, projection="3d")
    desenharTetraedro(ax)
    x, y, z = pontos
    px, py, pz = [0.0] + list(x[:6]), [0.0] + list(y[:6]), [0.0] + list(z[:6])
    ax.plot(px, py, pz, "o-", color="tab:red", ms=4, lw=1.2)
    ax.text(0, 0, 0, "centro ", fontsize=9, ha="right")
    for k in range(1, len(px)):
        ax.text(px[k], py[k], pz[k], f" {k}{seq[k - 1]}", fontsize=9)
    ax.set_title("primeiros passos")

    for lado, titulo, (x, y, z) in ((2, "sequência", pontos),
                                     (3, "mesma sequência embaralhada", pontosEmbaralhada)):
        ax = fig.add_subplot(1, 3, lado, projection="3d")
        desenharTetraedro(ax)
        passo = max(1, len(x) // 100000)
        ax.scatter(x[::passo], y[::passo], z[::passo], s=0.5, alpha=0.3,
                   color="tab:blue", linewidths=0)
        ax.set_title(titulo)
    fig.subplots_adjust(left=0, right=1, bottom=0, top=0.95, wspace=0)


# MAIN

# Entradas
nome = input("Arquivo com a sequência (FASTA): ")
k = int(input("Tamanho das palavras (Enter = 2): ") or 2)

print("\nVértices do tetraedro:")
for base, (vx, vy, vz) in VERTICES.items():
    print(f"   {base} = ({vx:>2}, {vy:>2}, {vz:>2})")

seq = lerSequencia(nome)
n = len(seq)
print(f"\nTamanho da sequência: {n} bases")

# Pontos do jogo do caos
inicio = time.perf_counter()
pontos = jogoDoCaos(seq)
x, y, z = pontos
print(f"Pontos calculados em {time.perf_counter() - inicio:.2f} s")
print("Primeiros pontos: (0, 0, 0)" + "".join(
    f" -> {seq[i]} ({x[i]:g}, {y[i]:g}, {z[i]:g})" for i in range(min(3, n))))

# Cantos do tetraedro (palavras de 1 base)
cantos = contarPalavras(seq, 1)
frequencia = {b: cantos.get(b, 0) / n for b in VERTICES}
print("\nPontos em cada canto (= quantidade de cada base):")
for b in VERTICES:
    print(f"   {b}: {cantos.get(b, 0)} ({100 * frequencia[b]:.2f} %)")

# Conferência: as últimas k bases lidas no ponto são as da sequência
random.seed(1)
sorteados = random.sample(range(k - 1, n), min(10000, n - k + 1))
iguais = sum(1 for i in sorteados if ultimasBases(x[i], y[i], z[i], k) == seq[i - k + 1:i + 1])
print(f"\nConferência em {len(sorteados)} pontos sorteados (últimas {k} bases lidas no ponto): "
      + ("ok" if iguais == len(sorteados) else f"ERRO em {len(sorteados) - iguais}"))

# Palavras de k bases: observado x esperado
total = n - k + 1
contagem = contarPalavras(seq, k)
palavras = sorted(contagem, key=lambda p: contagem[p] / esperado(p, frequencia, total))
print(f"\nPalavras de {k} bases (pontos na região / esperado):")
if len(palavras) > 16:
    print("   (só as 5 de menor e as 5 de maior razão)")
    palavras = palavras[:5] + palavras[-5:]
for p in palavras:
    e = esperado(p, frequencia, total)
    print(f"   {p}   observado {contagem[p]:>8}   esperado {e:>10.1f}   razão {contagem[p] / e:.2f}")

# Mesma sequência embaralhada: mesma composição, sem preferência de vizinhança
lista = list(seq)
random.shuffle(lista)
embaralhada = "".join(lista)
contagemE = contarPalavras(embaralhada, k)
razoes = [contagemE.get(p, 0) / esperado(p, frequencia, total) for p in contagem]
print(f"\nSequência embaralhada: razão observado/esperado entre {min(razoes):.3f} e {max(razoes):.3f}")

# Gráfico
desenhar(seq, pontos, jogoDoCaos(embaralhada))
plt.show()
