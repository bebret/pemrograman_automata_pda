"""
PDA (Pushdown Automata) pengenal ekspresi Postfix dan Prefix
dengan tampilan proses langkah demi langkah.

Alfabet  : operand = a-z, 0-9 (satu karakter) | operator = + - * /
Stack    : Z0 (dasar stack) dan X. Stack ditampilkan dengan TOP di kiri.
Spasi pada input diabaikan.
"""

OPERAND = set("abcdefghijklmnopqrstuvwxyz0123456789")
OPERATOR = set("+-*/")


def jenis(c):
    if c in OPERAND:
        return "operand"
    if c in OPERATOR:
        return "operator"
    return None


def header(judul):
    print(f"\n--- Proses PDA {judul} ---")
    print(f"{'Langkah':<8}{'State':<7}{'Baca':<7}{'Stack (top di kiri)':<22}Keterangan")
    print("-" * 78)


def baris(no, state, baca, stack, ket):
    isi = " ".join(reversed(stack))
    print(f"{no:<8}{state:<7}{baca:<7}{isi:<22}{ket}")


def hasil(ok):
    print(">> DITERIMA" if ok else ">> DITOLAK")
    return ok


def postfix_pda(s):
    s = s.replace(" ", "")
    header("POSTFIX")
    stack = ["Z0"]
    baris(0, "q0", "-", stack, "kondisi awal")

    for i, c in enumerate(s, 1):
        k = jenis(c)
        if k is None:
            baris(i, "q0", c, stack, "simbol tidak dikenal")
            return hasil(False)
        if k == "operand":
            stack.append("X")
            baris(i, "q0", c, stack, "operand -> push X")
        else:
            if stack.count("X") < 2:
                baris(i, "q0", c, stack, "operator butuh minimal 2 X di stack")
                return hasil(False)
            stack.pop()
            baris(i, "q0", c, stack, "operator -> pop 2 X, push 1 X")

    n = len(s)
    if stack != ["Z0", "X"]:
        if stack.count("X") == 0:
            baris(n + 1, "q0", "e", stack, "tidak ada operand")
        else:
            baris(n + 1, "q0", "e", stack, f"sisa {stack.count('X')} X (harus tepat 1)")
        return hasil(False)

    stack.pop()
    baris(n + 1, "q2", "e", stack, "cek akhir: pop X (tepat 1 X)")
    baris(n + 2, "qf", "e", stack, "stack tinggal Z0 -> state akhir")
    return hasil(True)


def prefix_pda(s):
    s = s.replace(" ", "")
    header("PREFIX")
    stack = ["Z0"]
    baris(0, "q0", "-", stack, "kondisi awal")
    stack.append("X")
    baris(1, "q1", "e", stack, "inisialisasi: butuh 1 operand (push X)")

    for i, c in enumerate(s, 2):
        if stack[-1] != "X":
            baris(i, "q1", c, stack, "ekspresi sudah lengkap tetapi input masih ada")
            return hasil(False)
        k = jenis(c)
        if k is None:
            baris(i, "q1", c, stack, "simbol tidak dikenal")
            return hasil(False)
        if k == "operand":
            stack.pop()
            baris(i, "q1", c, stack, "operand -> pop X (1 kebutuhan terpenuhi)")
        else:
            stack.append("X")
            baris(i, "q1", c, stack, "operator -> pop X, push XX (butuh +1)")

    n = len(s) + 2
    if stack != ["Z0"]:
        baris(n, "q1", "e", stack, f"masih butuh {stack.count('X')} operand lagi")
        return hasil(False)

    baris(n, "qf", "e", stack, "stack tinggal Z0 -> state akhir")
    return hasil(True)


def main():
    print("PDA Pengenal Notasi Postfix dan Prefix")
    print("Operand: a-z / 0-9, operator: + - * /   (ketik 'keluar' untuk berhenti)")
    while True:
        try:
            s = input("\nMasukkan ekspresi: ")
        except EOFError:
            break
        if s.strip().lower() == "keluar":
            break
        post = postfix_pda(s)
        pre = prefix_pda(s)

        print("\n=== KESIMPULAN ===")
        if post and pre:
            print("Valid sebagai POSTFIX dan PREFIX (satu operand saja)")
        elif post:
            print("Valid sebagai POSTFIX")
        elif pre:
            print("Valid sebagai PREFIX")
        else:
            print("Bukan postfix maupun prefix")


if __name__ == "__main__":
    main()
