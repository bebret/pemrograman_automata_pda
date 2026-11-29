"""
PDA (Pushdown Automata) pengenal ekspresi Postfix dan Prefix.

Fitur:
  1. Proses langkah demi langkah dengan stack digambar bertumpuk (isi huruf asli).
  2. Setelah proses selesai, program MENGGAMBAR DIAGRAM TRANSISI (state diagram)
     dan menyimpannya ke file PNG. Transisi yang dilewati oleh ekspresi input
     disorot warna merah.

Cara pakai:
    pip install matplotlib
    python pda_notasi_diagram.py

Perintah di prompt:
    <ekspresi>   -> proses ekspresi lalu buat diagram dengan jalur tersorot
    diagram      -> buat diagram polos (tanpa sorotan) untuk laporan
    (untuk setiap ekspresi juga dibuat jejak_postfix.png dan jejak_prefix.png,
     yaitu diagram jejak proses yang mengikuti panjang ekspresi)
    keluar       -> berhenti

Format label transisi:  baca, top / ganti
    contoh  operand, X / ε   = baca operand, top stack X, ganti dengan kosong (pop)
"""

import os
import sys
import subprocess
import textwrap

import matplotlib
matplotlib.use("Agg")  # menggambar ke file, tidak butuh jendela
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch

OPERAND = set("abcdefghijklmnopqrstuvwxyz0123456789")
OPERATOR = set("+-*/")
DASAR = "Z0"
REKAMAN = []  # catatan tiap langkah proses, dipakai untuk diagram jejak
BUKA_OTOMATIS = not os.environ.get("PDA_NO_OPEN")


def jenis(c):
    if c in OPERAND:
        return "operand"
    if c in OPERATOR:
        return "operator"
    return None


# ----------------------------------------------------------------------
# Bagian 1: tampilan proses (stack bertumpuk)
# ----------------------------------------------------------------------
def gambar_stack(stack, aksi=""):
    lebar = max(6, max(len(x) for x in stack) + 2)
    garis = "      +" + "-" * lebar + "+"
    print(garis)
    for i, isi in enumerate(reversed(stack)):
        tanda = "  <- top" if i == 0 else ""
        if i == 0 and aksi:
            tanda += f"  ({aksi})"
        print(f"      |{isi:^{lebar}}|{tanda}")
    print(garis)


def langkah(no, state, baca, stack, ket, aksi=""):
    REKAMAN.append(dict(no=no, state=state, baca=baca, stack=list(stack), ket=ket, aksi=aksi))
    print(f"\nLangkah {no} | state: {state} | baca: {baca}")
    print(f"  {ket}")
    gambar_stack(stack, aksi)


def judul(teks):
    REKAMAN.clear()
    print("\n" + "=" * 50)
    print(f" PROSES PDA {teks}")
    print("=" * 50)


def hasil(ok):
    print("\n>> HASIL: " + ("DITERIMA" if ok else "DITOLAK"))
    return ok


def jumlah_isi(stack):
    return len(stack) - 1  # semua selain Z0


# ----------------------------------------------------------------------
# Bagian 2: PDA. Parameter `jejak` mencatat id transisi yang dilewati.
# ----------------------------------------------------------------------
def postfix_pda(s, jejak):
    s = s.replace(" ", "")
    judul("POSTFIX")
    stack = [DASAR]
    langkah(0, "q0", "-", stack, "kondisi awal")

    for i, c in enumerate(s, 1):
        k = jenis(c)
        if k is None:
            langkah(i, "q0", c, stack, "simbol tidak dikenal -> DITOLAK")
            return hasil(False)
        if k == "operand":
            jejak.append("p_awal" if jumlah_isi(stack) == 0 else "p_operand")
            stack.append(c)
            langkah(i, "q0", c, stack, f"operand -> push '{c}'", "push")
        else:
            n_isi = jumlah_isi(stack)
            if n_isi >= 1:
                jejak.append("p_op1")          # q0 -> q1 : pop nilai pertama
            if n_isi < 2:
                langkah(i, "q0", c, stack,
                        f"operator '{c}' butuh minimal 2 nilai di stack -> DITOLAK")
                return hasil(False)
            jejak.append("p_op2")              # q1 -> q0 : pop nilai kedua, push hasil
            b = stack.pop()
            a = stack.pop()
            gabung = f"({a}{c}{b})"
            stack.append(gabung)
            langkah(i, "q0", c, stack,
                    f"operator -> pop '{b}' dan '{a}', push hasil {gabung}",
                    "pop 2, push 1")

    n = len(s)
    sisa = jumlah_isi(stack)
    if sisa >= 1:
        jejak.append("p_cek1")                 # q0 -> q2 : pop satu nilai
    if sisa != 1:
        alasan = "tidak ada operand" if sisa == 0 else f"sisa {sisa} nilai, harus tepat 1"
        langkah(n + 1, "q0", "e", stack, f"cek akhir: {alasan} -> DITOLAK")
        return hasil(False)

    akhir = stack.pop()
    langkah(n + 1, "q2", "e", stack, f"cek akhir: tepat 1 nilai ({akhir}), pop", "pop")
    jejak.append("p_cek2")                     # q2 -> qf
    langkah(n + 2, "qf", "e", stack, "stack tinggal Z0 -> state akhir")
    return hasil(True)


def prefix_pda(s, jejak):
    s = s.replace(" ", "")
    judul("PREFIX")
    stack = [DASAR]
    langkah(0, "q0", "-", stack, "kondisi awal")
    stack.append("?hasil")
    jejak.append("r_init")                     # q0 -> q1
    langkah(1, "q1", "e", stack, "inisialisasi: butuh 1 operand (slot untuk hasil)", "push")

    for i, c in enumerate(s, 2):
        if stack[-1] == DASAR:
            langkah(i, "q1", c, stack,
                    "ekspresi sudah lengkap tetapi input masih ada -> DITOLAK")
            return hasil(False)
        k = jenis(c)
        if k is None:
            langkah(i, "q1", c, stack, "simbol tidak dikenal -> DITOLAK")
            return hasil(False)
        pemilik = stack.pop()[1:]
        if k == "operand":
            jejak.append("r_operand")
            langkah(i, "q1", c, stack,
                    f"operand '{c}' mengisi slot milik '{pemilik}' -> pop", "pop")
        else:
            jejak.append("r_operator")
            stack.append(f"?{c}")
            stack.append(f"?{c}")
            langkah(i, "q1", c, stack,
                    f"operator '{c}' mengisi slot milik '{pemilik}', "
                    f"lalu butuh 2 operand baru -> push 2 slot", "pop, push 2")

    n = len(s) + 2
    if stack != [DASAR]:
        langkah(n, "q1", "e", stack,
                f"masih butuh {jumlah_isi(stack)} operand lagi -> DITOLAK")
        return hasil(False)

    jejak.append("r_akhir")                    # q1 -> qf
    langkah(n, "qf", "e", stack, "semua slot terisi, stack tinggal Z0 -> state akhir")
    return hasil(True)


# ----------------------------------------------------------------------
# Bagian 3: menggambar diagram transisi
# ----------------------------------------------------------------------
R = 0.62  # jari-jari lingkaran state

# Setiap edge: id, asal, tujuan, label, rad (lengkung), posisi label (x, y).
# Edge dengan asal == tujuan digambar sebagai self-loop.
DIAGRAM = {
    "postfix": {
        "judul": "Transition Diagram PDA - POSTFIX",
        "ukuran": (12.5, 6.8),
        "state": {"q0": (0.0, 0.0), "q1": (5.8, 2.6), "q2": (5.8, -2.6), "qf": (10.8, -2.6)},
        "akhir": {"qf"},
        "awal": "q0",
        "edge": [
            dict(id="p_awal", src="q0", dst="q0", label="operand, Z0 / X Z0",
                 loop=True, lpos=(-0.3, 2.4)),
            dict(id="p_operand", src="q0", dst="q0", label="operand, X / X X",
                 loop=True, lpos=(-0.3, 1.85)),
            dict(id="p_op1", src="q0", dst="q1", label="operator, X / ε",
                 rad=-0.2, lpos=(3.3, 2.9)),
            dict(id="p_op2", src="q1", dst="q0", label="ε, X / X",
                 rad=-0.2, lpos=(4.3, 0.3)),
            dict(id="p_cek1", src="q0", dst="q2", label="ε, X / ε",
                 rad=0.0, lpos=(1.6, -1.95)),
            dict(id="p_cek2", src="q2", dst="qf", label="ε, Z0 / Z0",
                 rad=0.0, lpos=(8.3, -2.1)),
        ],
        "catatan": ["Operator = pop 2 nilai lalu push 1 hasil (lewat q0 -> q1 -> q0).",
                    "Diterima jika sisa tepat 1 nilai, yaitu Z0 X di akhir input."],
    },
    "prefix": {
        "judul": "Transition Diagram PDA - PREFIX",
        "ukuran": (12.5, 5.6),
        "state": {"q0": (0.0, 0.0), "q1": (5.0, 0.0), "qf": (10.0, 0.0)},
        "akhir": {"qf"},
        "awal": "q0",
        "edge": [
            dict(id="r_init", src="q0", dst="q1", label="ε, Z0 / X Z0",
                 rad=0.0, lpos=(2.5, 0.4)),
            dict(id="r_operand", src="q1", dst="q1", label="operand, X / ε",
                 loop=True, lpos=(5.0, 1.8)),
            dict(id="r_operator", src="q1", dst="q1", label="operator, X / X X",
                 loop=True, lpos=(5.0, 2.35)),
            dict(id="r_akhir", src="q1", dst="qf", label="ε, Z0 / Z0",
                 rad=0.0, lpos=(7.5, 0.4)),
        ],
        "catatan": ["X = satu operand yang masih dibutuhkan. Awal: butuh 1 (Z0 X).",
                    "Operand mengurangi kebutuhan, operator menambah 1. Diterima jika kebutuhan = 0 (Z0)."],
    },
}

WARNA_BIASA = "#444444"
WARNA_SOROT = "#d62728"


def _gambar_loop(ax, x, y, warna, lebar):
    """Self-loop di atas lingkaran."""
    a = (x - 0.32, y + R * 0.95)
    b = (x + 0.32, y + R * 0.95)
    ax.add_patch(FancyArrowPatch(a, b, connectionstyle="arc3,rad=-2.6",
                                 arrowstyle="-|>", mutation_scale=16,
                                 color=warna, lw=lebar, zorder=2))


def gambar_diagram(kunci, jejak, nama_file, info_input=None):
    cfg = DIAGRAM[kunci]
    dipakai = set(jejak)
    state_dilewati = {cfg["awal"]}
    for e in cfg["edge"]:
        if e["id"] in dipakai:
            state_dilewati.update([e["src"], e["dst"]])

    fig, ax = plt.subplots(figsize=cfg["ukuran"])
    ax.set_aspect("equal")
    ax.axis("off")

    patches = {}
    for nama, (x, y) in cfg["state"].items():
        sorot = nama in state_dilewati and bool(jejak)
        lingkaran = Circle((x, y), R, fc="#ffe3e3" if sorot else "#f4f4f4",
                           ec=WARNA_SOROT if sorot else WARNA_BIASA, lw=2.2, zorder=3)
        ax.add_patch(lingkaran)
        patches[nama] = lingkaran
        if nama in cfg["akhir"]:  # lingkaran ganda
            ax.add_patch(Circle((x, y), R * 0.82, fc="none",
                                ec=WARNA_SOROT if sorot else WARNA_BIASA, lw=2.2, zorder=3))
        ax.text(x, y, nama, ha="center", va="center", fontsize=15,
                fontweight="bold", zorder=4)

    # panah start
    sx, sy = cfg["state"][cfg["awal"]]
    ax.add_patch(FancyArrowPatch((sx - 2.0, sy), (sx - R, sy), arrowstyle="-|>",
                                 mutation_scale=18, color=WARNA_BIASA, lw=2, zorder=2))
    ax.text(sx - 1.3, sy + 0.25, "start", ha="center", fontsize=11, color=WARNA_BIASA)

    # gambar transisi yang tidak terpakai dulu, yang terpakai (merah) paling akhir
    for e in sorted(cfg["edge"], key=lambda e: e["id"] in dipakai):
        sorot = e["id"] in dipakai
        warna = WARNA_SOROT if sorot else WARNA_BIASA
        lebar = 3.0 if sorot else 1.8
        x1, y1 = cfg["state"][e["src"]]
        if e.get("loop"):
            _gambar_loop(ax, x1, y1, warna, lebar)
        else:
            ax.add_patch(FancyArrowPatch(
                cfg["state"][e["src"]], cfg["state"][e["dst"]],
                patchA=patches[e["src"]], patchB=patches[e["dst"]],
                connectionstyle=f"arc3,rad={e.get('rad', 0.0)}",
                arrowstyle="-|>", mutation_scale=18, color=warna, lw=lebar, zorder=2))
        lx, ly = e["lpos"]
        ax.text(lx, ly, e["label"], ha="center", va="center", fontsize=11.5,
                color=warna, fontweight="bold" if sorot else "normal",
                bbox=dict(boxstyle="round,pad=0.25", fc="white",
                          ec=warna if sorot else "#bbbbbb", lw=1.2), zorder=5)

    # judul, info input, catatan
    xs = [p[0] for p in cfg["state"].values()]
    ys = [p[1] for p in cfg["state"].values()]
    ytop = max(max(ys) + 1.0, max(e["lpos"][1] for e in cfg["edge"]) + 0.7)
    ax.set_xlim(min(xs) - 2.4, max(xs) + 1.6)
    ax.set_ylim(min(ys) - 2.9, ytop + 1.7)
    ax.text((min(xs) + max(xs)) / 2, ytop + 1.2, cfg["judul"], ha="center",
            fontsize=16, fontweight="bold")
    if info_input:
        ax.text((min(xs) + max(xs)) / 2, ytop + 0.7, info_input, ha="center",
                fontsize=12, color=WARNA_SOROT, fontweight="bold")
    ax.text(min(xs) - 2.2, min(ys) - 1.35, "\n".join(cfg["catatan"]), ha="left",
            va="top", fontsize=10, color="#333333")
    ax.text(max(xs) + 1.5, min(ys) - 2.6,
            "Format: baca, top / ganti   (ε = tanpa baca / kosong)",
            ha="right", fontsize=9, color="#666666")

    fig.savefig(nama_file, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return os.path.abspath(nama_file)


def gambar_jejak(nama_diagram, rekaman, nama_file, diterima, s):
    """
    Diagram jejak proses: satu kotak per langkah, berisi state dan isi stack
    (huruf asli). Ukuran gambar menyesuaikan panjang ekspresi; jika panjang,
    langkah dilanjutkan ke baris berikutnya.
    """
    n = len(rekaman)
    teks_maks = max(len(x) for r in rekaman for x in r["stack"])
    box_w = max(1.5, 0.14 * teks_maks + 0.7)
    gap = 1.5
    pitch = box_w + gap
    kolom = max(2, int(15 // pitch))
    kolom_pakai = min(kolom, n)
    baris = (n + kolom - 1) // kolom
    dalam = max(len(r["stack"]) for r in rekaman)
    t_item = 0.44
    t_stack = dalam * t_item
    header_h = 1.3
    gap_baris = 1.7
    t_baris = header_h + t_stack + gap_baris
    skala = 0.75

    x_kanan = (kolom_pakai - 1) * pitch + box_w
    fig_w = max(8.0, (x_kanan + 3.4) * skala)
    fig_h = max(4.5, (baris * t_baris + 2.6) * skala)
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    ax.set_aspect("equal")
    ax.axis("off")

    warna_akhir = "#2ca02c" if diterima else WARNA_SOROT
    pusat = []  # (xc, yc) lingkaran state tiap langkah
    for i, r in enumerate(rekaman):
        baris_i, kol_i = divmod(i, kolom)
        x0 = kol_i * pitch
        y_top = -baris_i * t_baris
        xc, yc = x0 + box_w / 2, y_top - 0.75
        pusat.append((xc, yc))
        terakhir = i == n - 1

        # tabung stack
        base = y_top - header_h - t_stack
        for j, isi in enumerate(r["stack"]):
            warna_isi = "#eeeeee" if isi == DASAR else "#ffffff"
            if j == len(r["stack"]) - 1 and isi != DASAR:
                warna_isi = "#fff3b0"  # top
            ax.add_patch(plt.Rectangle((x0, base + j * t_item), box_w, t_item,
                                       fc=warna_isi, ec="#777777", lw=1.0, zorder=2))
            ax.text(x0 + box_w / 2, base + j * t_item + t_item / 2, isi, ha="center",
                    va="center", fontsize=10, zorder=3)
        ax.add_patch(plt.Rectangle((x0, base), box_w, t_stack, fc="none",
                                   ec="#333333", lw=1.8, zorder=4))

        # lingkaran state
        ec = warna_akhir if terakhir else "#333333"
        fc = ("#e3f6e3" if diterima else "#ffe3e3") if terakhir else "#f4f4f4"
        ax.add_patch(Circle((xc, yc), 0.42, fc=fc, ec=ec, lw=2.2, zorder=3))
        if r["state"] == "qf":
            ax.add_patch(Circle((xc, yc), 0.34, fc="none", ec=ec, lw=2.0, zorder=3))
        ax.text(xc, yc, r["state"], ha="center", va="center", fontsize=11,
                fontweight="bold", zorder=4)
        ax.text(xc, y_top - 0.05, f"Langkah {r['no']}", ha="center", va="bottom",
                fontsize=8.5, color="#777777")

        if terakhir:
            hasil_teks = "DITERIMA" if diterima else "DITOLAK"
            ax.text(xc, base - 0.25, hasil_teks, ha="center", va="top", fontsize=12,
                    fontweight="bold", color=warna_akhir)
            alasan = textwrap.fill(r["ket"].replace(" -> DITOLAK", ""), 30)
            ax.text(xc, base - 0.7, alasan, ha="center", va="top", fontsize=8,
                    color="#555555")

    # panah antar langkah (simbol yang dibaca ditulis di atas panah)
    for i in range(1, n):
        r = rekaman[i]
        simbol = "ε" if r["baca"] == "e" else ("" if r["baca"] == "-" else r["baca"])
        (xa, ya), (xb, yb) = pusat[i - 1], pusat[i]
        sama_baris = (i - 1) // kolom == i // kolom
        if sama_baris:
            ax.add_patch(FancyArrowPatch((xa + 0.42, ya), (xb - 0.42, yb),
                                         arrowstyle="-|>", mutation_scale=16,
                                         color="#444444", lw=1.8, zorder=2))
            xm = (xa + xb) / 2
            ax.text(xm, ya + 0.18, simbol, ha="center", va="bottom", fontsize=14,
                    fontweight="bold", color="#1f4e9c")
            ax.text(xm, ya - 0.12, r["aksi"], ha="center", va="top", fontsize=8,
                    color="#666666")
        else:
            b_prev = (i - 1) // kolom
            dasar_prev = -b_prev * t_baris - header_h - t_stack
            top_cur = -(i // kolom) * t_baris
            y_mid = (dasar_prev + top_cur) / 2
            x_r = x_kanan + 0.7
            x_l = -0.7
            jalur = [(xa + 0.42, ya), (x_r, ya), (x_r, y_mid), (x_l, y_mid), (x_l, yb)]
            ax.plot([q[0] for q in jalur], [q[1] for q in jalur], color="#444444",
                    lw=1.8, zorder=1)
            ax.add_patch(FancyArrowPatch((x_l, yb), (xb - 0.42, yb), arrowstyle="-|>",
                                         mutation_scale=16, color="#444444", lw=1.8,
                                         zorder=2))
            ax.text(x_kanan / 2, y_mid + 0.12, f"{simbol}   {r['aksi']}", ha="center",
                    va="bottom", fontsize=11, fontweight="bold", color="#1f4e9c")

    ax.set_xlim(-1.6, x_kanan + 1.6)
    ax.set_ylim(-(baris - 1) * t_baris - header_h - t_stack - 2.0, 1.9)
    ax.text(x_kanan / 2, 1.5, f"{nama_diagram} - Input: {s}", ha="center",
            fontsize=15, fontweight="bold")
    ax.text(-1.5, -(baris - 1) * t_baris - header_h - t_stack - 1.9,
            "Kotak kuning = top stack. Tulisan biru di panah = simbol yang dibaca "
            "(ε = tanpa baca).", ha="left", va="bottom", fontsize=9, color="#555555")

    fig.savefig(nama_file, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return os.path.abspath(nama_file)


def buka_file(path):
    if not BUKA_OTOMATIS:
        return
    try:
        if sys.platform.startswith("win"):
            os.startfile(path)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
    except Exception:
        pass


def buat_kedua_diagram(jejak_post, jejak_pre, s=None, post=None, pre=None,
                       rek_post=None, rek_pre=None):
    info_post = info_pre = None
    if s is not None:
        info_post = f"Input: {s}   ->   {'DITERIMA' if post else 'DITOLAK'}"
        info_pre = f"Input: {s}   ->   {'DITERIMA' if pre else 'DITOLAK'}"
    f1 = gambar_diagram("postfix", jejak_post, "diagram_postfix.png", info_post)
    f2 = gambar_diagram("prefix", jejak_pre, "diagram_prefix.png", info_pre)
    print("\nDiagram transisi (tetap, jalur dilewati berwarna merah):")
    print(f"  - {f1}")
    print(f"  - {f2}")
    berkas = [f1, f2]
    if rek_post and rek_pre:
        f3 = gambar_jejak("Jejak Proses POSTFIX", rek_post, "jejak_postfix.png", post, s)
        f4 = gambar_jejak("Jejak Proses PREFIX", rek_pre, "jejak_prefix.png", pre, s)
        print("Diagram jejak proses (mengikuti panjang ekspresi, stack berisi huruf asli):")
        print(f"  - {f3}")
        print(f"  - {f4}")
        berkas += [f3, f4]
    for f in berkas:
        buka_file(f)


# ----------------------------------------------------------------------
# Program utama
# ----------------------------------------------------------------------
def main():
    print("PDA Pengenal Notasi Postfix dan Prefix (+ diagram transisi)")
    print("Operand: a-z / 0-9, operator: + - * /")
    print("Ketik ekspresi, 'diagram' (diagram polos), atau 'keluar'.")
    while True:
        try:
            s = input("\nMasukkan ekspresi: ")
        except EOFError:
            break
        perintah = s.strip().lower()
        if perintah == "keluar":
            break
        if perintah == "diagram":
            buat_kedua_diagram([], [])
            continue

        jejak_post, jejak_pre = [], []
        post = postfix_pda(s, jejak_post)
        rek_post = list(REKAMAN)
        pre = prefix_pda(s, jejak_pre)
        rek_pre = list(REKAMAN)

        print("\n" + "=" * 50)
        print(" KESIMPULAN")
        print("=" * 50)
        if post and pre:
            print("Valid sebagai POSTFIX dan PREFIX (satu operand saja)")
        elif post:
            print("Valid sebagai POSTFIX")
        elif pre:
            print("Valid sebagai PREFIX")
        else:
            print("Bukan postfix maupun prefix")

        buat_kedua_diagram(jejak_post, jejak_pre, s.replace(" ", ""), post, pre,
                           rek_post, rek_pre)


if __name__ == "__main__":
    main()
