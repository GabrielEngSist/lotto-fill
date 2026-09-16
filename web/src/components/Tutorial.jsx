import { TUTORIAL_PASSOS } from "../lib/tutorial.js";

export function Tutorial({ aberto, indice, onIndice, onFechar }) {
  if (!aberto) return null;
  const passo = TUTORIAL_PASSOS[indice];
  const ultimo = indice === TUTORIAL_PASSOS.length - 1;
  return (
    <div
      className="tutorial"
      role="dialog"
      aria-modal="true"
      aria-labelledby="tutorial-titulo"
      onClick={(ev) => {
        if (ev.target === ev.currentTarget) onFechar();
      }}
    >
      <div className="tutorial-caixa">
        <p className="tutorial-indice">Passo {indice + 1} de {TUTORIAL_PASSOS.length}</p>
        <h2 id="tutorial-titulo">{passo.titulo}</h2>
        <div className="tutorial-corpo" dangerouslySetInnerHTML={{ __html: passo.html }} />
        <div className="tutorial-nav">
          <button type="button" className="btn claro" disabled={indice === 0} onClick={() => onIndice(indice - 1)}>
            Voltar
          </button>
          <button type="button" className="btn claro" onClick={onFechar}>Pular</button>
          <button type="button" className="btn azul" onClick={() => (ultimo ? onFechar() : onIndice(indice + 1))}>
            {ultimo ? "Concluir" : "Próximo"}
          </button>
        </div>
      </div>
    </div>
  );
}
