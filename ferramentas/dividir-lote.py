# Divide um áudio com N itens falados em sequência nos N-1 vales de menor energia entre eles.
# Uso: python3 ferramentas/dividir-lote.py <arquivo.pcm> <taxa> <N>  -> imprime os N+1 cortes em segundos (ou ERRO)
import sys, numpy as np
pcm, taxa, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
x = np.fromfile(pcm, dtype=np.int16).astype(np.float32) / 32768
h = int(0.01 * taxa)
env = np.array([np.sqrt((x[i:i + h] ** 2).mean()) for i in range(0, len(x) - h, h)])
if len(env) < 10: print('ERRO curto'); sys.exit()
env = np.convolve(env, np.ones(5) / 5, mode='same')        # suaviza 50 ms
pico = env.max()
fala = np.where(env > 0.05 * pico)[0]
ini, fim = fala[0], fala[-1]                                # descarta o silêncio das pontas
cand = [i for i in range(ini + 15, fim - 15) if env[i] <= env[i - 1] and env[i] <= env[i + 1]]
cand.sort(key=lambda i: env[i])
cortes = []
for i in cand:                                              # vales mais fundos, a pelo menos 250 ms um do outro
    if all(abs(i - c) >= 25 for c in cortes): cortes.append(i)
    if len(cortes) == n - 1: break
if len(cortes) != n - 1: print('ERRO vales', len(cortes)); sys.exit()
cortes.sort()
limites = [max(0, ini - 5)] + cortes + [min(len(env) - 1, fim + 10)]
for a, b in zip(limites, limites[1:]):                     # cada pedaço precisa ter fala de verdade
    if b - a < 15 or env[a:b].max() < 0.25 * pico: print('ERRO pedaco', a, b); sys.exit()
    if env[a:b].max() > 0 and min(env[a], env[b]) > 0.6 * env[a:b].max(): print('ERRO vale raso', a, b); sys.exit()
print(' '.join(f'{v * 0.01:.3f}' for v in limites))
