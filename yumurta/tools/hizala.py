# hizala.py — word timings WITHOUT a speech model (Whisper is not reachable in every environment).
#   python hizala.py <voice.wav> <script.txt> <out.json> [min_gap=0.12]
# Turkish is written as spoken, so a word's length is close to its syllable (vowel) count. The take is split at its
# silences; a dynamic program matches those silences to word boundaries (punctuation preferred, and each phrase's
# length must fit its syllables at one speaking rate); inside a phrase the time is shared out by syllables.
import sys, json, subprocess, math
import numpy as np

wav, script, out = sys.argv[1], sys.argv[2], sys.argv[3]
MIN_GAP = float(sys.argv[4]) if len(sys.argv) > 4 else .12
SR = 24000
y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                 capture_output=True, check=True).stdout, np.float32)
hop = SR // 100
fr = np.sqrt(np.mean(y[:len(y) // hop * hop].reshape(-1, hop) ** 2, 1) + 1e-12)
db = 20 * np.log10(fr)
speech = db > np.percentile(db, 95) - 38
idx = np.flatnonzero(speech)
T0, T1 = idx[0] / 100, (idx[-1] + 1) / 100
# silences inside the take
gaps, i = [], idx[0]
while i < idx[-1]:
    if not speech[i]:
        j = i
        while not speech[j]: j += 1
        if (j - i) / 100 >= MIN_GAP: gaps.append((i / 100, j / 100))
        i = j
    else: i += 1

words = open(script, encoding='utf-8').read().split()
V = set('aeıioöuüâîûAEIİOÖUÜÂÎÛ')
syl = [max(1, sum(c in V for c in w)) + .35 for w in words]          # + a little for the consonant clusters
cum = np.concatenate([[0], np.cumsum(syl)])
def punct(w):
    w = w.rstrip('"\'')
    return 2 if w[-1:] in '.?!:' else 1 if w[-1:] in ',;' else 0
P = [punct(w) for w in words]
n, G = len(words), len(gaps)
speak = (T1 - T0) - sum(b - a for a, b in gaps)
rate = speak / cum[-1]                                               # seconds per syllable unit

def seg_cost(a, b, t0, t1):         # words a..b-1 spoken between t0 and t1
    exp = (cum[b] - cum[a]) * rate
    c = 6 * math.log(max(t1 - t0, .05) / exp) ** 2
    c += sum(.9 if P[k] == 2 else .45 for k in range(a, b - 1) if P[k])   # a punctuation mark with no pause after it
    return c
def bound_cost(k, gap):             # a pause after word k-1
    d = gap[1] - gap[0]
    return 0 if P[k - 1] else .5 + .8 * min(d, .6)

# dp[j][k]: best cost with gap j placed after word k-1 (k = 1..n-1); a gap may also be skipped (it is then a pause
# inside a word group: cost grows with its length)
INF = 1e18
skipc = [1.5 * max(0, (b - a) - .1) + .15 for a, b in gaps]
dp = np.full((G, n), INF); bp = {}
for j in range(G):
    pre_skip = sum(skipc[:j])
    for k in range(1, n):
        best = seg_cost(0, k, T0, gaps[j][0]) + pre_skip; arg = None
        for jp in range(j):
            sk = sum(skipc[jp + 1:j])
            for kp in range(1, k):
                if dp[jp][kp] >= INF: continue
                c = dp[jp][kp] + sk + seg_cost(kp, k, gaps[jp][1], gaps[j][0])
                if c < best: best, arg = c, (jp, kp)
        dp[j][k] = best + bound_cost(k, gaps[j]); bp[(j, k)] = arg
best, end = seg_cost(0, n, T0, T1) + sum(skipc), None
for j in range(G):
    sk = sum(skipc[j + 1:])
    for k in range(1, n):
        c = dp[j][k] + sk + seg_cost(k, n, gaps[j][1], T1)
        if c < best: best, end = c, (j, k)
chosen = []
while end: chosen.append(end); end = bp[end]
chosen.reverse()
# phrases -> word times by syllables
cuts = [(0, T0)] + [(k, None, gaps[j]) for j, k in chosen]
segs, prev_k, prev_t = [], 0, T0
for j, k in chosen:
    segs.append((prev_k, k, prev_t, gaps[j][0])); prev_k, prev_t = k, gaps[j][1]
segs.append((prev_k, n, prev_t, T1))
res = []
for a, b, t0, t1 in segs:
    tot = cum[b] - cum[a]
    for k in range(a, b):
        s = t0 + (t1 - t0) * (cum[k] - cum[a]) / tot; e = t0 + (t1 - t0) * (cum[k + 1] - cum[a]) / tot
        res.append({'word': words[k], 'start': round(s, 3), 'end': round(e, 3)})
json.dump({'words': res, 'duration': round(len(y) / SR, 3)}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('gaps', G, 'used', len(chosen), 'cost %.2f' % best, '| speech %.2f-%.2f s' % (T0, T1))
for a, b, t0, t1 in segs: print('%6.2f-%6.2f  %s' % (t0, t1, ' '.join(words[a:b])))
