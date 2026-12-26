import { useMemo, useState } from "react";
import { EstrelaFavorito } from "../components/EstrelaFavorito.jsx";
import { BarraFavoritos, FavoritoLinha } from "../components/FavoritoLinha.jsx";
import { chaveJogo, jogoEhFavorito, textoJogo } from "../lib/format.js";

function formatarQuando(iso) {
  if (!iso) return "";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });
}

export function MeusDados({ s, onUsar, onUsarFavorito, onUsarFavoritos }) {
  const [marcados, setMarcados] = useState(() => new Set());
  const [favMarcados, setFavMarcados] = useState(() => new Set());

  const gruposFav = useMemo(() => {
    const mapa = new Map();
    for (const item of s.favoritosSalvos || []) {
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
  }, [s.favoritosSalvos]);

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

  const marcarTodosFav = (idsFav, ligado) => {
    setFavMarcados((prev) => {
      const proximo = new Set(prev);
      for (const id of idsFav) {
        if (ligado) proximo.add(id);
        else proximo.delete(id);
      }
      return proximo;
    });
  };

  const alternarFav = (id) => {
    setFavMarcados((prev) => {
      const proximo = new Set(prev);
      if (proximo.has(id)) proximo.delete(id);
      else proximo.add(id);
      return proximo;
    });
  };

  return (
    <main className="pagina-dados">
      <section className="card">
        <h2>Meus dados</h2>
        <p className="ajuda">
          Carrinhos nomeados e apostas favoritas gravadas neste computador. Marque várias favoritas para adicionar ou excluir de uma vez; o ícone no fim da linha faz a mesma ação em um jogo só.
        </p>
        {s.erroCarrinhos && <p className="ajuda aviso-erro">{s.erroCarrinhos}</p>}
        {s.erroFavoritos && <p className="ajuda aviso-erro">{s.erroFavoritos}</p>}

        <h3 className="subtitulo-dados">Apostas favoritas</h3>
        {!gruposFav.length && !s.erroFavoritos && (
          <p className="ajuda">Nenhuma aposta favorita ainda. No carrinho, toque na estrela de um jogo.</p>
        )}
        {gruposFav.map((grupo) => {
          const idsFav = grupo.itens.map((item) => item.id).filter((id) => id != null);
          const escolhidos = grupo.itens.filter((item) => favMarcados.has(item.id));
          return (
            <div key={`fav-${grupo.chave}`} className="grupo-carrinho">
              <h3>{grupo.nome}</h3>
              <BarraFavoritos
                ids={idsFav}
                marcados={favMarcados}
                onMarcarTodos={(ligado) => marcarTodosFav(idsFav, ligado)}
                onAdicionar={() => onUsarFavoritos(escolhidos)}
                onExcluir={() => {
                  void s.excluirFavoritosSalvos(escolhidos.map((item) => item.id)).then((n) => {
                    if (n) marcarTodosFav(escolhidos.map((item) => item.id), false);
                  });
                }}
              />
              <ul className="lista-salvos lista-favs-salvos">
                {grupo.itens.map((item) => (
                  <FavoritoLinha
                    key={item.id}
                    item={item}
                    modalidade={{ largura_digitos: 2 }}
                    marcado={favMarcados.has(item.id)}
                    onMarcar={alternarFav}
                    onAdicionar={onUsarFavorito}
                    onExcluir={(id) => void s.excluirFavoritoSalvo(id)}
                  />
                ))}
              </ul>
            </div>
          );
        })}

        <h3 className="subtitulo-dados">Carrinhos</h3>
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
                  <p className="rotulo">Jogos ({item.jogos?.length || 0})</p>
                  <ul className="inspecao-jogos">
                    {(item.jogos || []).length
                      ? (item.jogos || []).map((jogo, i) => (
                        <li key={`${item.id}-${chaveJogo(jogo)}-${i}`} className="jogo-linha">
                          <span className="jogo-texto">
                            {textoJogo(jogo, i + 1, { largura_digitos: 2 })}
                          </span>
                          <EstrelaFavorito
                            ligado={jogoEhFavorito(s.favoritosSalvos, item.modalidade, jogo)}
                            onClick={() => void s.alternarFavoritoDeJogo(jogo, item.modalidade, item.nome)}
                          />
                        </li>
                      ))
                      : <li className="vazio">Este carrinho não tem jogos.</li>}
                  </ul>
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
