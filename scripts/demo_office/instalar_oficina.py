#!/usr/bin/env python3
"""Instala la oficina de demos a nivel usuario.

- Enlaza cada subagente de `.cursor/agents/` en `~/.cursor/agents/`, o lo copia con `--copiar`.
- Crea `~/.cursor/demo-office/oficina`, un enlace a este clon, por el que los subagentes leen el
  protocolo, las lecciones, la plantilla del board y las skills de Revenue Cloud desde cualquier
  repositorio de demo.
- Crea la bandeja privada `~/.cursor/demo-office/lecciones-bandeja.md` si no existe.

Es idempotente. Solo sustituye lo que instaló (enlaces a este clon o rutas anotadas en
`~/.cursor/demo-office/instalados.txt`); cualquier otro fichero con el mismo nombre se deja y se
informa como conflicto. `--desinstalar` quita lo instalado y conserva la bandeja.

Uso:
    python3 scripts/demo_office/instalar_oficina.py [--copiar] [--dry-run]
    python3 scripts/demo_office/instalar_oficina.py --desinstalar [--dry-run]
"""
from __future__ import annotations

import argparse
import filecmp
import re
import shutil
import sys
from pathlib import Path
from typing import Callable, List, Set

REPO = Path(__file__).resolve().parents[2]
SOURCE_AGENTS = REPO / ".cursor" / "agents"
NAME_LINE = re.compile(r"^name:\s*(\S+)\s*$", re.MULTILINE)

BANDEJA_INICIAL = """# Bandeja de lecciones de la oficina de demos

Privada: no se versiona. Solo escribe `director-demo`, con fecha y agente. Las lecciones genéricas
pasan a `docs/guides/demo-office/lecciones.md` de la oficina por pull request, sin datos del
cliente.

"""


class Oficina:
    def __init__(self, home: Path, copiar: bool, dry_run: bool) -> None:
        self.agents_dir = home / ".cursor" / "agents"
        self.office = home / ".cursor" / "demo-office"
        self.link = self.office / "oficina"
        self.bandeja = self.office / "lecciones-bandeja.md"
        self.manifest = self.office / "instalados.txt"
        self.copiar, self.dry_run = copiar, dry_run
        self.conflicts: List[str] = []

    def act(self, message: str, action: Callable[[], None]) -> None:
        print(("[dry-run] " if self.dry_run else "") + message)
        if not self.dry_run:
            action()

    def installed(self) -> Set[Path]:
        if not self.manifest.is_file():
            return set()
        return {Path(line) for line in self.manifest.read_text().splitlines() if line.strip()}

    def is_ours(self, dest: Path, installed: Set[Path]) -> bool:
        if dest in installed:
            return True
        return dest.is_symlink() and dest.resolve().parent == SOURCE_AGENTS.resolve()

    def up_to_date(self, dest: Path, source: Path) -> bool:
        if self.copiar:
            return dest.is_file() and not dest.is_symlink() and filecmp.cmp(dest, source, shallow=False)
        return dest.is_symlink() and dest.resolve() == source.resolve()

    def place(self, dest: Path, source: Path) -> None:
        if dest.is_symlink() or dest.exists():
            dest.unlink()
        if self.copiar:
            shutil.copy2(source, dest)
        else:
            dest.symlink_to(source)

    def install(self) -> int:
        agents = sorted(SOURCE_AGENTS.glob("*.md"))
        problems = frontmatter_problems(agents)
        if not agents or problems:
            for problem in problems or [f"no hay subagentes en {SOURCE_AGENTS}"]:
                print(f"ERROR: {problem}", file=sys.stderr)
            return 1
        installed = self.installed()
        if not self.dry_run:
            self.agents_dir.mkdir(parents=True, exist_ok=True)
            self.office.mkdir(parents=True, exist_ok=True)
        verb = "copia" if self.copiar else "enlace"
        done: Set[Path] = set()
        for source in agents:
            dest = self.agents_dir / source.name
            if not dest.exists() and not dest.is_symlink():
                self.act(f"crea {verb} {dest}", lambda d=dest, s=source: self.place(d, s))
            elif not self.is_ours(dest, installed):
                self.conflicts.append(f"{dest} ya existe y no lo instaló la oficina")
                continue
            elif self.up_to_date(dest, source):
                print(f"al día {dest}")
            else:
                self.act(f"actualiza {verb} {dest}", lambda d=dest, s=source: self.place(d, s))
            done.add(dest)

        if self.link.is_symlink():
            if self.link.resolve() == REPO.resolve():
                print(f"al día {self.link}")
            else:
                self.act(f"reapunta {self.link} -> {REPO}", self.relink)
        elif self.link.exists():
            self.conflicts.append(f"{self.link} existe y no es un enlace")
        else:
            self.act(f"crea enlace {self.link} -> {REPO}", self.relink)

        if self.bandeja.exists():
            print(f"conserva {self.bandeja}")
        else:
            self.act(f"crea {self.bandeja}", lambda: self.bandeja.write_text(BANDEJA_INICIAL))

        keep = {p for p in installed if p.is_symlink() or p.exists()} | done
        self.act(f"anota {len(keep)} rutas en {self.manifest}", lambda: self.write_manifest(keep))
        return self.report()

    def relink(self) -> None:
        if self.link.is_symlink():
            self.link.unlink()
        self.link.symlink_to(REPO, target_is_directory=True)

    def write_manifest(self, paths: Set[Path]) -> None:
        self.manifest.write_text("".join(f"{p}\n" for p in sorted(paths)))

    def uninstall(self) -> int:
        installed = self.installed()
        candidates = set(installed)
        if self.agents_dir.is_dir():
            candidates |= {p for p in self.agents_dir.glob("*.md") if self.is_ours(p, installed)}
        for dest in sorted(candidates):
            if dest.is_symlink() or dest.is_file():
                self.act(f"quita {dest}", dest.unlink)
        if self.link.is_symlink():
            self.act(f"quita {self.link}", self.link.unlink)
        if self.manifest.exists():
            self.act(f"quita {self.manifest}", self.manifest.unlink)
        if self.bandeja.exists():
            print(f"conserva {self.bandeja} (privada; bórrala a mano si ya no la quieres)")
        return self.report()

    def report(self) -> int:
        for conflict in self.conflicts:
            print(f"CONFLICTO: {conflict}", file=sys.stderr)
        return 1 if self.conflicts else 0


def frontmatter_problems(agents: List[Path]) -> List[str]:
    problems = []
    for path in agents:
        text = path.read_text()
        head = text.split("---", 2)[1] if text.startswith("---") and text.count("---") >= 2 else ""
        name = NAME_LINE.search(head)
        if not name or name.group(1) != path.stem:
            problems.append(f"{path.name}: el frontmatter debe empezar el fichero con name: {path.stem}")
        elif "description:" not in head:
            problems.append(f"{path.name}: falta description en el frontmatter")
    return problems


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--copiar", action="store_true",
                        help="copia los subagentes en vez de enlazarlos (vuelve a ejecutarlo tras cada cambio)")
    parser.add_argument("--desinstalar", action="store_true", help="quita lo instalado; conserva la bandeja")
    parser.add_argument("--dry-run", action="store_true", help="muestra lo que haría sin tocar nada")
    parser.add_argument("--home", type=Path, default=Path.home(), help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    oficina = Oficina(args.home.expanduser(), args.copiar, args.dry_run)
    return oficina.uninstall() if args.desinstalar else oficina.install()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
