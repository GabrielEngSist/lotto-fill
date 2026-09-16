import { useMemo, useState } from "react";
import { textoJogo } from "../lib/format.js";

function formatarQuando(iso) {
  if (!iso) return "";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });
}

export function MeusDados({ s, onUsar }) {
  const [marcados, setMarcados] = useState(() => new Set());

  const grupos = useMemo(() => {
    const mapa = new Map();
    for (const item of s.carrinhosSalvos) {
      const chave = item.modalidade || "outros";
      if (!mapa.has(chave)) {
        mapa.set(chave, {
          chave,
          nome: item.modalidade_nome || chave,
          itens: [],
        });
      }
      mapa.get(chave).itens.push(item);
    }
    return [...mapa.values()];
  }, [s.carrinhosSalvos]);

  const ids = useMemo(
    () => s.carrinhosSalvos.map((c) => c.id).filter((id) => id != null),
    [s.carrinhosSalvos],
  );
  const todosMarcados = ids.length > 0 && ids.every((id) => marcados.has(id));
  const selecionados = s.carrinhosSalvos.filter((c) => marcados.has(c.id));

  const alternar = (id) => {
    setMarcados((prev) => {
      const proximo = new Set(prev);
      if (proximo.has(id)) proximo.delete(id);
      else proximo.add(id);
      return proximo;
    });
  };

  const marcarTodos = (ligado) => {
    setMarcados(ligado ? new Set(ids) : new Set());
  };

  return (
    <main className="pagina-dados">
      <section className="card">
        <h2>Meus dados</h2>
        <p className="ajuda">
          Carrinhos gravados neste computador. Eles entram aqui quando você clica em Salvar carrinho ou envia com “Salvar como favorito” marcado. Inspecione os números, reenvie à Caixa, abra na Loterias ou marque vários para baixar CSVs.
        </p>
        {s.erroCarrinhos && <p className="ajuda aviso-erro">{s.erroCarrinhos}</p>}
        {!grupos.length && !s.erroCarrinhos && (
          <p className="ajuda">Nenhum carrinho salvo ainda. Monte os jogos na Loterias e toque em Salvar carrinho.</p>
        )}
        {grupos.length ? (
          <div className="linha barra-salvos">
            <label className="check">
              <input
                type="checkbox"
                checked={todosMarcados}
                onChange={(ev) => marcarTodos(ev.target.checked)}
              />
              Selecionar todos
            </label>
            <button
              type="button"
              className="btn escuro"
              disabled={!selecionados.length}
              onClick={() => s.exportarCarrinhosCsv(selecionados)}
            >
              Exportar CSV{selecionados.length ? ` (${selecionados.length})` : ""}
            </button>
          </div>
        ) : null}
        {grupos.map((grupo) => (
          <div key={grupo.chave} className="grupo-carrinho">
            <h3>{grupo.nome}</h3>
            <ul className="lista-salvos">
              {grupo.itens.map((item) => (
                <li key={item.id} className={marcados.has(item.id) ? "marcado" : ""}>
                  <label className="check salvo-check">
                    <input
                      type="checkbox"
                      checked={marcados.has(item.id)}
                      onChange={() => alternar(item.id)}
                    />
                    <span className="salvo-nome">{item.nome}</span>
                  </label>
                  <p className="ajuda">
                    {item.concurso ? `Concurso ${item.concurso}` : "Concurso ainda não identificado"}
                    {item.ultimo_sorteado ? ` · último sorteio ${item.ultimo_sorteado}` : ""}
                    {item.concurso_enviado ? ` · enviado ao ${item.concurso_enviado}` : " · ainda não enviado"}
                    {item.teimosinha ? ` · Teimosinha ${item.teimosinha}` : ""}
                    {item.cotas > 1 ? ` · ${item.cotas} cotas` : ""}
                    {item.origem === "import" ? " · importado" : ""}
                    {item.criado_em ? ` · ${formatarQuando(item.criado_em)}` : ""}
                  </p>
                  <details className="inspecao" open>
                    <summary>{item.jogos?.length || 0} jogo(s) — inspecionar</summary>
                    <ul className="inspecao-jogos">
                      {(item.jogos || []).map((jogo, i) => (
                        <li key={`${item.id}-${i}`}>{textoJogo(jogo, i + 1, { largura_digitos: 2 })}</li>
                      ))}
                    </ul>
                  </details>
                  <div className="linha">
                    <button type="button" className="btn verde" onClick={() => s.reenviarCarrinhoSalvo(item)}>
                      Reenviar à Caixa
                    </button>
                    <button type="button" className="btn azul" onClick={() => onUsar(item)}>
                      Usar na Loterias
                    </button>
                    <button
                      type="button"
                      className="btn claro"
                      onClick={() => s.excluirCarrinhoSalvo(item.id, item.nome)}
                    >
                      Excluir
                    </button>
                  </div>
                </li>
              ))}
            </ul>
          </div>
        ))}
      </section>
    </main>
  );
}
