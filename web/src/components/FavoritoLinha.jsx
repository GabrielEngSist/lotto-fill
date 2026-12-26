import { textoJogo } from "../lib/format.js";

function IconeCarrinho() {
  return (
    <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
      <path d="M6 7h15l-1.4 9H8.2L6 7z" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinejoin="round" />
      <path d="M6 7 5 3H2" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
      <circle cx="9.5" cy="19.5" r="1.4" fill="currentColor" />
      <circle cx="17.5" cy="19.5" r="1.4" fill="currentColor" />
    </svg>
  );
}

function IconeLixeira() {
  return (
    <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
      <path d="M5 7h14M10 7V5h4v2M8 7l1 12h6l1-12" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export function FavoritoLinha({
  item,
  modalidade,
  marcado,
  onMarcar,
  onAdicionar,
  onExcluir,
}) {
  return (
    <li className={`linha-fav${marcado ? " marcado" : ""}`}>
      <label className="check check-fav">
        <input
          type="checkbox"
          checked={Boolean(marcado)}
          onChange={() => onMarcar(item.id)}
          aria-label="Selecionar esta aposta favorita"
        />
      </label>
      <span className="jogo-texto">
        {textoJogo(item.jogo, 1, modalidade || { largura_digitos: 2 }).replace(/^\d+\s+/, "")}
      </span>
      <div className="acoes-linha">
        <button
          type="button"
          className="btn-icone"
          aria-label="Adicionar ao carrinho"
          data-tip="Colocar este jogo no carrinho atual."
          onClick={() => onAdicionar(item)}
        >
          <IconeCarrinho />
        </button>
        <button
          type="button"
          className="btn-icone perigo"
          aria-label="Excluir dos favoritos"
          data-tip="Tirar esta aposta dos favoritos."
          onClick={() => onExcluir(item.id)}
        >
          <IconeLixeira />
        </button>
      </div>
    </li>
  );
}

export function BarraFavoritos({ ids, marcados, onMarcarTodos, onAdicionar, onExcluir }) {
  const todos = ids.length > 0 && ids.every((id) => marcados.has(id));
  const n = ids.filter((id) => marcados.has(id)).length;
  return (
    <div className="linha barra-salvos">
      <label className="check">
        <input
          type="checkbox"
          checked={todos}
          onChange={(ev) => onMarcarTodos(ev.target.checked)}
        />
        Selecionar todos
      </label>
      <button type="button" className="btn azul" disabled={!n} onClick={onAdicionar}>
        Adicionar ao carrinho{n ? ` (${n})` : ""}
      </button>
      <button type="button" className="btn claro" disabled={!n} onClick={onExcluir}>
        Excluir{n ? ` (${n})` : ""}
      </button>
    </div>
  );
}
