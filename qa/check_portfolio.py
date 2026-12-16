#!/usr/bin/env python3
"""Teste leve de QA do portfólio Leonardo Koga.

Uso: python3 qa/check_portfolio.py [index.html]

Verifica, sem acesso à rede e sem dependências:
  1. Os quadrados são exatamente 17, numerados de 01 a 17, em ordem,
     sem falta, sem repetição e sem número fora da sequência.
  2. Cada quadrado tem título e URL não vazios.
  3. Nenhum vídeo ou post repetido (mesmo ID de YouTube, Vimeo ou
     Instagram em dois quadrados).
  4. Os links principais existem (e-mail, Instagram, YouTube, Vimeo).
  5. A estrutura básica do HTML está presente.

Sai com código 0 quando tudo passa e 1 quando algo falha.
"""

import html
import re
import sys
from pathlib import Path

EXPECTED_SQUARES = 17


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("index.html")
    failures = []
    passes = []

    def check(name, ok, detail=""):
        (passes if ok else failures).append(name)
        print(f"{'PASS' if ok else 'FAIL'} - {name}" + (f" ({detail})" if detail else ""))

    try:
        raw = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"FAIL - arquivo não encontrado: {path}")
        return 1
    except UnicodeDecodeError:
        print("FAIL - arquivo não está em UTF-8 válido")
        return 1

    text = html.unescape(raw)

    # 1. Numeração dos quadrados
    projects = re.findall(r'data-project="(\d+)"', text)
    expected = [f"{i:02d}" for i in range(1, EXPECTED_SQUARES + 1)]
    check(
        "quadrados numerados de 01 a 17 em ordem",
        projects == expected,
        f"encontrado: {projects}" if projects != expected else f"{len(projects)} quadrados",
    )

    # 2. Título e URL em cada quadrado
    titles = [t.strip() for t in re.findall(r'data-title="([^"]+)"', text)]
    urls = [u.strip() for u in re.findall(r'data-url="([^"]+)"', text)]
    check("cada quadrado tem título", len(titles) == len(projects) and all(titles),
          f"{len(titles)} títulos para {len(projects)} quadrados")
    check("cada quadrado tem URL", len(urls) == len(projects) and all(urls),
          f"{len(urls)} URLs para {len(projects)} quadrados")

    # 3. Nenhum vídeo/post repetido
    def video_id(url):
        m = re.search(r"youtube\.com/watch\?v=([A-Za-z0-9_-]+)", url)
        if m:
            return ("youtube", m.group(1))
        m = re.search(r"youtube-nocookie\.com/embed/([A-Za-z0-9_-]+)", url)
        if m:
            return ("youtube", m.group(1))
        m = re.search(r"vimeo\.com/(\d+)", url)
        if m:
            return ("vimeo", m.group(1))
        m = re.search(r"instagram\.com/(?:p|reel)/([A-Za-z0-9_-]+)", url)
        if m:
            return ("instagram", m.group(1))
        m = re.search(r"instagram\.com/([A-Za-z0-9._]+)/?$", url)
        if m:
            return ("instagram-perfil", m.group(1))
        return ("outro", url)

    seen = {}
    duplicates = []
    for num, url in zip(projects, urls):
        kind, vid = video_id(url)
        key = (kind, vid)
        if key in seen:
            duplicates.append(f"{kind}:{vid} nos quadrados {seen[key]} e {num}")
        else:
            seen[key] = num
    check("nenhum vídeo ou post repetido", not duplicates, "; ".join(duplicates))

    # 4. Links principais
    check("e-mail leokoga@gmail.com presente", "mailto:leokoga@gmail.com" in text)
    check("Instagram @leokoga presente", "instagram.com/leokoga" in text)
    check("Instagram @crewi.d presente", "instagram.com/crewi.d" in text)
    check("links do YouTube presentes", "youtube.com" in text)
    check("links do Vimeo presentes", "vimeo.com" in text)

    # 5. Estrutura básica
    check("doctype html presente", text.lstrip().lower().startswith("<!doctype html>"))
    check("html em pt-BR", '<html lang="pt-BR"' in text)
    check("tag <title> presente", bool(re.search(r"<title>[^<]+</title>", text)))
    check("nenhum quadrado 18 ou além", not re.search(r'data-project="(1[8-9]|[2-9]\d)"', text))

    print(f"\n{len(passes)} passaram, {len(failures)} falharam.")
    if failures:
        print("Falhas: " + "; ".join(failures))
        return 1
    print("QA ok.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
