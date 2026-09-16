import { Tip } from "./Tip.jsx";
import { textoJogo } from "../lib/format.js";

export function Carrinho({ s }) {
  const m = s.modalidade;
  return (
    <aside className="card carrinho">
      <div className="faixa-carrinho">
        <h2>Carrinho</h2>
        <span data-tip="Quantos jogos você já guardou para este concurso. Trocar de modalidade esvazia esta lista.">
          {s.jogosLista.length} jogo(s)
        </span>
      </div>
      <p className="concurso-carrinho" data-tip="O concurso em aberto é o último resultado publicado no site das loterias da Caixa mais 1. Se você não enviar agora, na hora do envio busco de novo e atualizo.">
        {s.concursoAtual?.concurso
          ? `Concurso ${s.concursoAtual.concurso}`
          : "Identificando o concurso…"}
      </p>
      <p className="ajuda">
        {s.concursoAtual?.ultimo_sorteado
          ? `Último resultado da Caixa: ${s.concursoAtual.ultimo_sorteado}. Este carrinho é do próximo.`
          : "Ao gravar um jogo, consulto o último resultado no site das loterias da Caixa e somo 1."}
        {s.concursoAtual?.concurso_enviado
          ? ` Enviado ao concurso ${s.concursoAtual.concurso_enviado}.`
          : ""}
      </p>

      <label className="rotulo" htmlFor="nome-carrinho">
        Nome do carrinho
        <Tip texto="Nome do favorito no site da Caixa, se a caixa abaixo estiver marcada. Ex.: Lotofácil Independência — família." />
      </label>
      <p className="ajuda">Ex.: Lotofácil Independência — família.</p>
      <input
        id="nome-carrinho"
        type="text"
        value={s.nomeCarrinho}
        data-tip="Aparece no site da Caixa ao salvar o carrinho como favorito."
        onChange={(ev) => s.setNomeCarrinho(ev.target.value)}
      />

      <label className="check" data-tip="Se estiver marcado, ao enviar o carrinho também é gravado neste computador (Meus dados) e o site da Caixa tenta salvar o favorito. Para gravar agora, sem enviar, use Salvar carrinho.">
        <input
          type="checkbox"
          checked={s.salvarFav}
          onChange={(ev) => s.setSalvarFav(ev.target.checked)}
        />
        Salvar como favorito
      </label>

      <label className="rotulo" htmlFor="teimosinha">
        Teimosinha (próximos sorteios)
        <Tip texto="0 = só o concurso atual. 2 = este e os dois seguintes: o preço é multiplicado por 3. Ex.: um jogo de R$ 3,50 com Teimosinha 2 vira R$ 10,50." />
      </label>
      <p className="ajuda">0 = só este concurso. 2 = este e os 2 seguintes (o valor triplica).</p>
      <input
        id="teimosinha"
        type="number"
        min={0}
        max={12}
        value={s.teimosinha}
        data-tip="Número de concursos extras. 0 não cobra a mais. 1 cobra o dobro, 2 o triplo, e assim por diante."
        onChange={(ev) => s.setTeimosinha(Number(ev.target.value))}
      />

      <label className="rotulo" htmlFor="cotas">
        Cotas do bolão
        <Tip texto="Em quantas pessoas o valor total será dividido. Vale para o preço do carrinho e também para a estimativa de prêmio (cada faixa ÷ cotas). Ex.: R$ 7,00 em 2 cotas = R$ 3,50 por pessoa." />
      </label>
      <p className="ajuda">Quantas pessoas entram neste jogo. O valor por pessoa aparece embaixo.</p>
      <input
        id="cotas"
        type="number"
        min={1}
        max={100}
        value={s.cotas}
        data-tip="1 = só você. 4 = o total dividido por quatro pessoas."
        onChange={(ev) => s.setCotas(Number(ev.target.value))}
      />

      <p className="rotulo">
        Jogos no carrinho
        <Tip texto="Cada linha é uma aposta. A estrela grava só esse jogo nos favoritos, para você reaproveitar depois. O carrinho inteiro continua sendo salvo em Salvar carrinho." />
      </p>
      <ul className="lista inspecao-jogos" data-tip="Clique na linha para destacá-la. A estrela salva a aposta nos favoritos deste computador.">
        {s.jogosLista.length
          ? s.jogosLista.map((item, i) => (
            <li
              key={`${item.chave}-${i}`}
              className={`jogo-linha${item.sel ? " sel" : ""}`}
              onClick={() => s.setSelecionadoLista(i)}
            >
              <span className="jogo-texto">{item.texto}</span>
              <button
                type="button"
                className={item.favorito ? "btn-fav ligado" : "btn-fav"}
                aria-pressed={item.favorito}
                aria-label={item.favorito ? "Remover dos favoritos" : "Salvar como favorito"}
                data-tip={item.favorito ? "Esta aposta já está nos favoritos. Clique para tirar." : "Salvar só este jogo como aposta favorita, sem gravar o carrinho inteiro."}
                onClick={(ev) => {
                  ev.stopPropagation();
                  void s.alternarFavoritoJogo(i);
                }}
              >
                {item.favorito ? "★" : "☆"}
              </button>
            </li>
          ))
          : <li className="vazio">Nenhum jogo ainda. Marque o volante e toque em Colocar no carrinho.</li>}
      </ul>
      <div className="linha">
        <button type="button" className="btn claro" data-tip="Apaga só o jogo destacado na lista. Se nada estiver selecionado, o programa avisa." onClick={s.removerSelecionado}>
          Remover selecionado
        </button>
        <button type="button" className="btn claro" data-tip="Apaga todos os jogos do carrinho, depois de confirmar." onClick={s.esvaziar}>
          Esvaziar
        </button>
      </div>

      {s.favoritosDaModalidade?.length ? (
        <details className="mais" open>
          <summary data-tip="Apostas que você marcou com a estrela. Clique para colocar de novo neste carrinho.">
            Favoritos desta modalidade ({s.favoritosDaModalidade.length})
          </summary>
          <ul className="lista inspecao-jogos lista-favs">
            {s.favoritosDaModalidade.map((item) => (
              <li key={item.id} className="jogo-linha">
                <span className="jogo-texto">
                  {textoJogo(item.jogo, 1, m || { largura_digitos: 2 }).replace(/^\d+\s+/, "")}
                </span>
                <button
                  type="button"
                  className="btn azul miudo"
                  onClick={() => s.adicionarFavoritoAoCarrinho(item)}
                >
                  Adicionar
                </button>
              </li>
            ))}
          </ul>
        </details>
      ) : null}

      <details className="mais">
        <summary data-tip="Atalho para gerar vários jogos aleatórios de uma vez, sem clicar no volante.">Mais jogos (opcional)</summary>
        <p className="ajuda">Gera vários jogos aleatórios de uma vez, sem marcar o volante. Ex.: 5 jogos de 15 dezenas.</p>
        <div className="linha">
          <label>
            Dezenas
            <input
              type="number"
              min={m?.min_dezenas || 1}
              max={m?.max_dezenas || 50}
              value={s.dezLote}
              data-tip="Quantos números cada jogo gerado terá. Ex.: 15 na Lotofácil."
              onChange={(ev) => s.setDezLote(Number(ev.target.value))}
            />
          </label>
          <label>
            Jogos
            <input
              type="number"
              min={1}
              max={500}
              value={s.qtdLote}
              data-tip="Quantos jogos novos entram no carrinho agora. Ex.: 5."
              onChange={(ev) => s.setQtdLote(Number(ev.target.value))}
            />
          </label>
          <button type="button" className="btn azul" data-tip="Cria esses jogos ao acaso e já coloca no carrinho." onClick={s.gerarLote}>
            Gerar e colocar
          </button>
        </div>
        <div className="linha">
          <label>
            Completar até
            <input
              type="number"
              min={1}
              max={500}
              value={s.completar}
              data-tip="Se o carrinho tem 3 jogos e você pede 10, nascem 7 jogos simples (quantidade mínima da modalidade)."
              onChange={(ev) => s.setCompletar(Number(ev.target.value))}
            />
          </label>
          <button type="button" className="btn azul" data-tip="Gera jogos simples até o carrinho chegar nesse número." onClick={s.completarCarrinho}>
            Completar
          </button>
        </div>
      </details>

      <div className="total" data-tip="Soma automática dos jogos + Teimosinha. A linha laranja é o valor dividido pelas cotas.">
        <p className="ajuda">Valor total</p>
        <p className="preco">{s.totais.total}</p>
        <p className="por-cota">{s.totais.porCota}</p>
      </div>

      <button type="button" className="btn azul bloco" data-tip="Grava este carrinho neste computador, com o nome acima. Você vê a lista em Meus dados." onClick={() => s.salvarCarrinhoLocal().catch((e) => alert(e))}>
        Salvar carrinho
      </button>
      <button type="button" className="btn azul bloco" data-tip="Mostra no rodapé o preço de cada jogo e a chance de ganhar algum prêmio. Não envia nada à Caixa." onClick={() => s.simular().catch((e) => alert(e))}>
        Simular chances
      </button>
      <button type="button" className="btn escuro bloco" data-tip="Baixa um CSV com os jogos do carrinho, no mesmo formato que o Importar CSV aceita." onClick={() => s.baixarPlanilha().catch((e) => alert(e))}>
        Gerar planilha
      </button>
      <button type="button" className="btn verde bloco" data-tip="Abre o site oficial e marca os jogos. Se “Salvar como favorito” estiver marcado, grava o carrinho neste computador antes. O pagamento (Pix, cartão) é só no site da Caixa." onClick={() => s.enviar().catch((e) => alert(e))}>
        Enviar ao site da Caixa
      </button>
    </aside>
  );
}
