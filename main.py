import timeit
from pathlib import Path

# Константи
ARTICLES = {
    "стаття 1": "стаття 1.txt",
    "стаття 2": "стаття 2.txt",
}

NUMBER = 100
REPEAT = 5
FAKE_SUBSTRING = "вигаданий_підрядок_якого_немає_в_тексті"


# --- Боєра-Мура (правило поганого символу) ---
def boyer_moore_search(text: str, pattern: str) -> int:
    n, m = len(text), len(pattern)
    if m == 0:
        return 0
    if m > n:
        return -1
    # для кожного символу — індекс його останнього входження в патерн
    last = {ch: i for i, ch in enumerate(pattern)}
    s = 0
    while s <= n - m:
        j = m - 1
        while j >= 0 and pattern[j] == text[s + j]:
            j -= 1
        if j < 0:
            return s
        s += max(1, j - last.get(text[s + j], -1))
    return -1


# --- Кнута-Морріса-Пратта ---
def kmp_search(text: str, pattern: str) -> int:
    n, m = len(text), len(pattern)
    if m == 0:
        return 0
    if m > n:
        return -1
    # префікс-функція: lps[i] — довжина найдовшого префікса патерна,
    # що збігається із суфіксом pattern[:i + 1]
    lps = [0] * m
    length = 0
    i = 1
    while i < m:
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        elif length:
            length = lps[length - 1]
        else:
            i += 1
    i = j = 0
    while i < n:
        if pattern[j] == text[i]:
            i += 1
            j += 1
            if j == m:
                return i - j
        elif j:
            j = lps[j - 1]
        else:
            i += 1
    return -1


# --- Рабіна-Карпа ---
def rabin_karp_search(text: str, pattern: str) -> int:
    n, m = len(text), len(pattern)
    if m == 0:
        return 0
    if m > n:
        return -1
    base, mod = 256, 10**9 + 7
    hpow = pow(base, m - 1, mod)
    p_hash = t_hash = 0
    for i in range(m):
        p_hash = (p_hash * base + ord(pattern[i])) % mod
        t_hash = (t_hash * base + ord(text[i])) % mod
    for i in range(n - m + 1):
        if p_hash == t_hash and text[i:i + m] == pattern:
            return i
        if i < n - m:
            t_hash = (t_hash - ord(text[i]) * hpow) % mod
            t_hash = (t_hash * base + ord(text[i + m])) % mod
    return -1


ALGORITHMS = {
    "Боєра-Мура": boyer_moore_search,
    "Кнута-Морріса-Пратта": kmp_search,
    "Рабіна-Карпа": rabin_karp_search,
}


def measure(func, text: str, pattern: str) -> float:
    """Середній час одного пошуку: мінімум із повторів timeit, поділений на number."""
    times = timeit.repeat(lambda: func(text, pattern), number=NUMBER, repeat=REPEAT)
    return min(times) / NUMBER


def write_markdown(results: list, per_text: dict, overall: dict, fastest_overall: str) -> None:
    lines = [
        "# Порівняння швидкодії алгоритмів пошуку підрядка",
        "",
        f"Вимірювання: `timeit` (number={NUMBER}, repeat={REPEAT}), у таблиці — середній час одного пошуку в секундах.",
        "",
        "| Текст | Підрядок | Боєра-Мура | Кнута-Морріса-Пратта | Рабіна-Карпа |",
        "|---|---|---:|---:|---:|",
    ]
    for r in results:
        lines.append(
            f"| {r['text']} | {r['kind']} | {r['Боєра-Мура']:.8f} "
            f"| {r['Кнута-Морріса-Пратта']:.8f} | {r['Рабіна-Карпа']:.8f} |"
        )

    lines += ["", "## Найшвидший алгоритм для кожного тексту", ""]
    for article, totals in per_text.items():
        fastest = min(totals, key=totals.get)
        lines.append(f"- **{article}:** {fastest} (сукупний час {totals[fastest]:.8f} с)")

    lines += [
        "",
        "## Найшвидший алгоритм в цілому",
        "",
        f"- **{fastest_overall}** (сукупний час {overall[fastest_overall]:.8f} с)",
        "",
        "## Висновки",
        "",
        "- **Боєра-Мура** зазвичай найшвидший: правило поганого символу дозволяє пропускати великі фрагменти тексту.",
        "- **Кнута-Морріса-Пратта** повільніший: текст переглядається послідовно, без стрибків.",
        "- **Рабіна-Карпа** найповільніший: на кожну позицію витрачається час на перерахунок хеша.",
    ]
    Path("results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\nВисновки збережено у results.md")


def main() -> None:
    results = []
    for article, filename in ARTICLES.items():
        text = Path(filename).read_text(encoding="utf-8").lstrip("\ufeff")
        # існуючий підрядок — фрагмент із середини тексту
        existing = text[len(text) // 2: len(text) // 2 + 50].strip()
        print(f"{article}: існуючий підрядок = {existing!r}")
        for kind, pattern in (("існуючий", existing), ("вигаданий", FAKE_SUBSTRING)):
            row = {"text": article, "kind": kind, "pattern": pattern}
            for name, func in ALGORITHMS.items():
                row[name] = measure(func, text, pattern)
            results.append(row)

    print(f"\nВимірювання: number={NUMBER}, repeat={REPEAT}")
    header = f"{'Текст':<10} {'Підрядок':<10}" + "".join(f"{name:>24}" for name in ALGORITHMS)
    print(header)
    print("-" * len(header))
    for r in results:
        print(f"{r['text']:<10} {r['kind']:<10}" + "".join(f"{r[name]:>24.8f}" for name in ALGORITHMS))

    # сукупний час кожного алгоритму для кожного тексту та загалом
    per_text = {}
    for article in ARTICLES:
        rows = [r for r in results if r["text"] == article]
        per_text[article] = {name: sum(r[name] for r in rows) for name in ALGORITHMS}
    overall = {name: sum(r[name] for r in results) for name in ALGORITHMS}

    print("\nСукупний час (сек):")
    for article, totals in per_text.items():
        fastest = min(totals, key=totals.get)
        print(f"  {article}: найшвидший — {fastest} ({totals[fastest]:.8f} с)")
    fastest_overall = min(overall, key=overall.get)
    print(f"  Загалом: найшвидший — {fastest_overall} ({overall[fastest_overall]:.8f} с)")

    write_markdown(results, per_text, overall, fastest_overall)


if __name__ == "__main__":
    main()
