import { Tip } from "./Tip.jsx";

export function Pills({ modalidades, ativa, onEscolher, ajuda, dica }) {
  return (
    <>
      <p className="ajuda concursos-ajuda">
        {ajuda || "Clique no concurso. A escolhida fica com fundo colorido e texto branco."}
        <Tip texto={dica || "Cada bolinha é um concurso da Caixa (Lotofácil, Mega-Sena, Quina…). Trocar de concurso esvazia o carrinho, porque os números de um não valem no outro."} />
      </p>
      <nav className="concursos" aria-label="Concursos">
        {modalidades.map((m) => {
          const selecionada = ativa === m.chave;
          return (
            <button
              key={m.chave}
              type="button"
              className={`pill${selecionada ? " ativa" : ""}`}
              style={{
                borderColor: m.cor,
                background: selecionada ? m.cor : "#fff",
                color: selecionada ? "#fff" : m.cor,
              }}
              data-tip={`${m.nome}: ${m.descricao_faixa}. Clique para escolher. Trocar de concurso esvazia o carrinho.`}
              onClick={() => onEscolher(m.chave)}
            >
              {m.nome}
            </button>
          );
        })}
      </nav>
    </>
  );
}
