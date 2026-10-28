# -*- coding: utf-8 -*-
"""生成三首测试纯音乐（wav），用于验证音乐打分台。"""
import wave, struct, math, random, os

SR = 44100
D = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/04_学术论文/_audio_test"


def write(fn, buf):
    w = wave.open(fn, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(b"".join(struct.pack("<h", max(-32000, min(32000, int(v * 32000)))) for v in buf))
    w.close()


def env(N, r=0.5):
    A = int(N * 0.01)
    R = max(1, int(N * r))
    out = [1.0] * N
    for i in range(N):
        e = 1.0
        if i < A:
            e = i / max(1, A)
        if i > N - R:
            e = min(e, (N - i) / R)
        out[i] = e
    return out


def tone(f, dur, amp=0.3, harm=(1.0, 0.5, 0.28, 0.15, 0.08)):
    N = int(dur * SR)
    e = env(N, 0.5)
    s = sum(harm)
    out = [0.0] * N
    for i in range(N):
        t = i / SR
        v = 0.0
        for k, a in enumerate(harm, 1):
            v += a * math.sin(2 * math.pi * f * k * t)
        out[i] = v * e[i] * amp / s
    return out


def mix(dst, src, at):
    s = int(at * SR)
    for i, v in enumerate(src):
        if 0 <= s + i < len(dst):
            dst[s + i] += v


def kick(dur=0.22):
    N = int(dur * SR)
    out = [0.0] * N
    for i in range(N):
        t = i / SR
        f = 110 * math.exp(-18 * t) + 42
        out[i] = math.sin(2 * math.pi * f * t) * math.exp(-9 * t) * 0.55
    return out


def hat(dur=0.05):
    N = int(dur * SR)
    out = [0.0] * N
    for i in range(N):
        out[i] = (random.random() * 2 - 1) * math.exp(-40 * (i / SR)) * 0.16
    return out


def pad_chord(freqs, dur, amp):
    """带轻微颤音与失谐的和弦垫，柔和、谐波丰富。"""
    N = int(dur * SR)
    e = env(N, 0.45)
    out = [0.0] * N
    for f in freqs:
        for det in (-0.4, 0.0, 0.4):
            ff = f * (1 + det / 100.0)
            for i in range(N):
                t = i / SR
                vib = 1 + 0.002 * math.sin(2 * math.pi * 5.2 * t)
                out[i] += (math.sin(2 * math.pi * ff * vib * t) * 0.6
                           + math.sin(2 * math.pi * ff * 2 * t) * 0.22
                           + math.sin(2 * math.pi * ff * 3 * t) * 0.10)
    for i in range(N):
        out[i] = out[i] * e[i] * amp / (len(freqs) * 3)
    return out


def main():
    os.makedirs(D, exist_ok=True)

    # ---------- 1. C 大调 / 100 BPM / 有鼓 ----------
    n = int(20 * SR)
    b1 = [0.0] * n
    CH = {
        "C": [261.63, 329.63, 392.00],
        "G": [196.00, 246.94, 293.66],
        "Am": [220.00, 261.63, 329.63],
        "F": [174.61, 220.00, 261.63],
    }
    prog = ["C", "G", "Am", "F"] * 5
    for b, ch in enumerate(prog):
        mix(b1, pad_chord(CH[ch], 2.35, 0.55), b * 1.2)
    beat = 60 / 100
    for b in range(int(20 / beat)):
        mix(b1, kick(), b * beat)
        mix(b1, hat(), b * beat)
        mix(b1, hat(), b * beat + beat * 0.5)
    write(os.path.join(D, "01_C大调_100BPM.wav"), b1)

    # ---------- 2. 失谐音簇 + 噪声，无节拍 ----------
    n = int(20 * SR)
    random.seed(7)
    b2 = [0.0] * n
    for i in range(n):
        t = i / SR
        v = 0.0
        for f in (220, 233, 247, 262, 277):
            v += math.sin(2 * math.pi * f * t) * 0.11
        v += (random.random() * 2 - 1) * 0.22
        b2[i] = v * 0.7
    write(os.path.join(D, "02_失谐音簇_噪声.wav"), b2)

    # ---------- 3. 五声音阶旋律 + 切分节奏 / 128 BPM ----------
    n = int(20 * SR)
    b3 = [0.0] * n
    SCALE = [261.63, 293.66, 329.63, 392.00, 440.00, 523.25]  # 宫商角徵羽
    beat = 60 / 128
    random.seed(3)
    pos = 0.0
    while pos < 19.0:
        f = SCALE[random.randrange(len(SCALE))]
        dur = beat * random.choice([0.5, 0.5, 1, 1, 1.5])
        # 故意错开 1/3 拍，制造切分
        off = beat * random.choice([0, 0, 0.33, 0.66])
        mix(b3, tone(f, dur * 1.4, 0.42, (1.0, 0.42, 0.20, 0.09)), pos + off)
        pos += dur
    for b in range(int(20 / beat)):
        mix(b3, kick(), b * beat)
        if b % 2 == 1:
            mix(b3, hat(), b * beat + beat * 0.33)
            mix(b3, hat(), b * beat + beat * 0.66)
    write(os.path.join(D, "03_五声切分_128BPM.wav"), b3)

    for f in sorted(os.listdir(D)):
        p = os.path.join(D, f)
        print(f, round(os.path.getsize(p) / 1024, 0), "KB")


main()
