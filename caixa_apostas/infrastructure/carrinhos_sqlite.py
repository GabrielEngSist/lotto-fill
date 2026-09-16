"""Persistência local (SQLite) dos carrinhos nomeados por modalidade."""

from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path

from caixa_apostas.domain.carrinho import ORIGENS, CarrinhoSalvo
from caixa_apostas.domain.favorito import ApostaFavorita, chave_aposta
from caixa_apostas.domain.jogo import Jogo
from caixa_apostas.infrastructure.resultados_sqlite import pasta_dados

_LOCK = threading.RLock()
_CONEXAO: sqlite3.Connection | None = None
_CAMINHO: Path | None = None


def caminho_banco() -> Path:
    if _CAMINHO is not None:
        return _CAMINHO
    return pasta_dados() / "app.sqlite"


def definir_caminho(caminho: Path | None) -> None:
    global _CAMINHO
    with _LOCK:
        _fechar()
        _CAMINHO = Path(caminho) if caminho else None


def resetar() -> None:
    definir_caminho(None)


def _fechar() -> None:
    global _CONEXAO
    if _CONEXAO is not None:
        _CONEXAO.close()
        _CONEXAO = None


def _conectar() -> sqlite3.Connection:
    global _CONEXAO
    if _CONEXAO is not None:
        return _CONEXAO
    destino = caminho_banco()
    destino.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(destino), check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript(
        """
        CREATE TABLE IF NOT EXISTS carrinhos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            modalidade TEXT NOT NULL,
            teimosinha INTEGER NOT NULL DEFAULT 0,
            cotas INTEGER NOT NULL DEFAULT 1,
            origem TEXT NOT NULL DEFAULT 'manual',
            criado_em TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS apostas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            carrinho_id INTEGER NOT NULL,
            ordem INTEGER NOT NULL,
            identificador TEXT NOT NULL,
            dezenas TEXT NOT NULL,
            extras TEXT NOT NULL,
            linha INTEGER NOT NULL,
            numeros_brutos TEXT NOT NULL,
            FOREIGN KEY (carrinho_id) REFERENCES carrinhos(id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_carrinhos_modalidade
            ON carrinhos (modalidade, criado_em DESC);
        CREATE TABLE IF NOT EXISTS favoritos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            modalidade TEXT NOT NULL,
            nome TEXT NOT NULL DEFAULT '',
            chave TEXT NOT NULL,
            identificador TEXT NOT NULL,
            dezenas TEXT NOT NULL,
            extras TEXT NOT NULL,
            linha INTEGER NOT NULL DEFAULT 0,
            numeros_brutos TEXT NOT NULL,
            criado_em TEXT NOT NULL,
            UNIQUE (modalidade, chave)
        );
        CREATE INDEX IF NOT EXISTS idx_favoritos_modalidade
            ON favoritos (modalidade, criado_em DESC);
        """
    )
    _garantir_colunas(con)
    con.commit()
    _CONEXAO = con
    return con


def _garantir_colunas(con: sqlite3.Connection) -> None:
    cols = {row[1] for row in con.execute("PRAGMA table_info(carrinhos)")}
    for coluna, tipo in (
        ("concurso", "INTEGER"),
        ("ultimo_sorteado", "INTEGER"),
        ("concurso_enviado", "INTEGER"),
        ("enviado_em", "TEXT"),
    ):
        if coluna not in cols:
            con.execute(f"ALTER TABLE carrinhos ADD COLUMN {coluna} {tipo}")


def _jogo_de_row(row: sqlite3.Row) -> Jogo:
    return Jogo(
        identificador=str(row["identificador"] or ""),
        dezenas=list(json.loads(row["dezenas"] or "[]")),
        linha=int(row["linha"] or 0),
        extras=dict(json.loads(row["extras"] or "{}")),
        numeros_brutos=str(row["numeros_brutos"] or ""),
    )


def _opt_int(row: sqlite3.Row, chave: str) -> int | None:
    if chave not in row.keys():
        return None
    valor = row[chave]
    if valor is None or valor == "":
        return None
    return int(valor)


def _gravar_apostas(
    con: sqlite3.Connection, carrinho_id: int, jogos: list[Jogo]
) -> None:
    con.execute("DELETE FROM apostas WHERE carrinho_id = ?", (carrinho_id,))
    for i, jogo in enumerate(jogos):
        con.execute(
            """
            INSERT INTO apostas (
                carrinho_id, ordem, identificador, dezenas, extras,
                linha, numeros_brutos
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                carrinho_id,
                i,
                jogo.identificador,
                json.dumps(list(jogo.dezenas), ensure_ascii=False),
                json.dumps(dict(jogo.extras), ensure_ascii=False),
                int(jogo.linha or i + 1),
                jogo.numeros_brutos or jogo.identificador,
            ),
        )


def _carregar(con: sqlite3.Connection, row: sqlite3.Row) -> CarrinhoSalvo:
    apostas = con.execute(
        """
        SELECT identificador, dezenas, extras, linha, numeros_brutos
        FROM apostas
        WHERE carrinho_id = ?
        ORDER BY ordem ASC, id ASC
        """,
        (int(row["id"]),),
    ).fetchall()
    return CarrinhoSalvo(
        id=int(row["id"]),
        nome=str(row["nome"]),
        modalidade=str(row["modalidade"]),
        teimosinha=int(row["teimosinha"] or 0),
        cotas=max(1, int(row["cotas"] or 1)),
        origem=str(row["origem"] or "manual"),
        criado_em=str(row["criado_em"] or ""),
        concurso=_opt_int(row, "concurso"),
        ultimo_sorteado=_opt_int(row, "ultimo_sorteado"),
        concurso_enviado=_opt_int(row, "concurso_enviado"),
        enviado_em=str(row["enviado_em"] or "") if "enviado_em" in row.keys() else "",
        jogos=[_jogo_de_row(item) for item in apostas],
    )


class CarrinhosSqliteAdapter:
    def salvar(self, carrinho: CarrinhoSalvo) -> CarrinhoSalvo:
        origem = carrinho.origem if carrinho.origem in ORIGENS else "manual"
        agora = carrinho.criado_em or datetime.now(timezone.utc).isoformat()
        with _LOCK:
            con = _conectar()
            cur = con.execute(
                """
                INSERT INTO carrinhos (
                    nome, modalidade, teimosinha, cotas, origem, criado_em,
                    concurso, ultimo_sorteado, concurso_enviado, enviado_em
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    carrinho.nome,
                    carrinho.modalidade,
                    int(carrinho.teimosinha or 0),
                    max(1, int(carrinho.cotas or 1)),
                    origem,
                    agora,
                    carrinho.concurso,
                    carrinho.ultimo_sorteado,
                    carrinho.concurso_enviado,
                    carrinho.enviado_em or None,
                ),
            )
            cid = int(cur.lastrowid)
            _gravar_apostas(con, cid, list(carrinho.jogos))
            con.commit()
            row = con.execute(
                "SELECT * FROM carrinhos WHERE id = ?", (cid,)
            ).fetchone()
            return _carregar(con, row)

    def atualizar(self, carrinho: CarrinhoSalvo) -> CarrinhoSalvo:
        if carrinho.id is None:
            raise KeyError("carrinho não encontrado")
        origem = carrinho.origem if carrinho.origem in ORIGENS else "manual"
        with _LOCK:
            con = _conectar()
            existe = con.execute(
                "SELECT id FROM carrinhos WHERE id = ?",
                (int(carrinho.id),),
            ).fetchone()
            if existe is None:
                raise KeyError("carrinho não encontrado")
            con.execute(
                """
                UPDATE carrinhos SET
                    nome = ?, teimosinha = ?, cotas = ?, origem = ?,
                    concurso = ?, ultimo_sorteado = ?,
                    concurso_enviado = ?, enviado_em = ?
                WHERE id = ?
                """,
                (
                    carrinho.nome,
                    int(carrinho.teimosinha or 0),
                    max(1, int(carrinho.cotas or 1)),
                    origem,
                    carrinho.concurso,
                    carrinho.ultimo_sorteado,
                    carrinho.concurso_enviado,
                    carrinho.enviado_em or None,
                    int(carrinho.id),
                ),
            )
            _gravar_apostas(con, int(carrinho.id), list(carrinho.jogos))
            con.commit()
            row = con.execute(
                "SELECT * FROM carrinhos WHERE id = ?",
                (int(carrinho.id),),
            ).fetchone()
            return _carregar(con, row)

    def listar(self, modalidade: str | None = None) -> list[CarrinhoSalvo]:
        with _LOCK:
            con = _conectar()
            if modalidade:
                rows = con.execute(
                    """
                    SELECT * FROM carrinhos
                    WHERE modalidade = ?
                    ORDER BY criado_em DESC, id DESC
                    """,
                    (modalidade,),
                ).fetchall()
            else:
                rows = con.execute(
                    """
                    SELECT * FROM carrinhos
                    ORDER BY modalidade ASC, criado_em DESC, id DESC
                    """
                ).fetchall()
            return [_carregar(con, row) for row in rows]

    def obter(self, carrinho_id: int) -> CarrinhoSalvo | None:
        with _LOCK:
            con = _conectar()
            row = con.execute(
                "SELECT * FROM carrinhos WHERE id = ?",
                (int(carrinho_id),),
            ).fetchone()
            if row is None:
                return None
            return _carregar(con, row)

    def excluir(self, carrinho_id: int) -> bool:
        with _LOCK:
            con = _conectar()
            cur = con.execute(
                "DELETE FROM carrinhos WHERE id = ?",
                (int(carrinho_id),),
            )
            con.commit()
            return cur.rowcount > 0

    def salvar_favorito(self, item: ApostaFavorita) -> ApostaFavorita:
        agora = item.criado_em or datetime.now(timezone.utc).isoformat()
        chave = item.chave or chave_aposta(item.jogo)
        jogo = item.jogo
        with _LOCK:
            con = _conectar()
            existente = con.execute(
                "SELECT id FROM favoritos WHERE modalidade = ? AND chave = ?",
                (item.modalidade, chave),
            ).fetchone()
            if existente is not None:
                return self._carregar_favorito(
                    con.execute(
                        "SELECT * FROM favoritos WHERE id = ?",
                        (int(existente["id"]),),
                    ).fetchone()
                )
            cur = con.execute(
                """
                INSERT INTO favoritos (
                    modalidade, nome, chave, identificador, dezenas, extras,
                    linha, numeros_brutos, criado_em
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item.modalidade,
                    item.nome or "",
                    chave,
                    jogo.identificador,
                    json.dumps(list(jogo.dezenas), ensure_ascii=False),
                    json.dumps(dict(jogo.extras), ensure_ascii=False),
                    int(jogo.linha or 0),
                    jogo.numeros_brutos or jogo.identificador,
                    agora,
                ),
            )
            con.commit()
            row = con.execute(
                "SELECT * FROM favoritos WHERE id = ?",
                (int(cur.lastrowid),),
            ).fetchone()
            return self._carregar_favorito(row)

    def listar_favoritos(self, modalidade: str | None = None) -> list[ApostaFavorita]:
        with _LOCK:
            con = _conectar()
            if modalidade:
                rows = con.execute(
                    """
                    SELECT * FROM favoritos
                    WHERE modalidade = ?
                    ORDER BY criado_em DESC, id DESC
                    """,
                    (modalidade,),
                ).fetchall()
            else:
                rows = con.execute(
                    """
                    SELECT * FROM favoritos
                    ORDER BY modalidade ASC, criado_em DESC, id DESC
                    """
                ).fetchall()
            return [self._carregar_favorito(row) for row in rows]

    def obter_favorito_por_chave(
        self, modalidade: str, chave: str
    ) -> ApostaFavorita | None:
        with _LOCK:
            con = _conectar()
            row = con.execute(
                "SELECT * FROM favoritos WHERE modalidade = ? AND chave = ?",
                (modalidade, chave),
            ).fetchone()
            if row is None:
                return None
            return self._carregar_favorito(row)

    def excluir_favorito(self, favorito_id: int) -> bool:
        with _LOCK:
            con = _conectar()
            cur = con.execute(
                "DELETE FROM favoritos WHERE id = ?",
                (int(favorito_id),),
            )
            con.commit()
            return cur.rowcount > 0

    @staticmethod
    def _carregar_favorito(row: sqlite3.Row) -> ApostaFavorita:
        return ApostaFavorita(
            id=int(row["id"]),
            modalidade=str(row["modalidade"]),
            nome=str(row["nome"] or ""),
            chave=str(row["chave"] or ""),
            criado_em=str(row["criado_em"] or ""),
            jogo=_jogo_de_row(row),
        )
