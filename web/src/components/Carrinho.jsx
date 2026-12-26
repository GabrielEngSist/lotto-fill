import { useMemo, useState } from "react";
import { Tip } from "./Tip.jsx";
import { EstrelaFavorito } from "./EstrelaFavorito.jsx";
import { BarraFavoritos, FavoritoLinha } from "./FavoritoLinha.jsx";

export function Carrinho({ s }) {
  const m = s.modalidade;
  const [favMarcados, setFavMarcados] = useState(() => new Set());
  const idsFav = useMemo(
    () => (s.favoritosDaModalidade || []).map((item) => item.id).filter((id) => id != null),
    [s.favoritosDaModalidade],
  );
  const escolhidosFav = useMemo(
    () => (s.favoritosDaModalidade || []).filter((item) => favMarcados.has(item.id)),
    [favMarcados, s.favoritosDaModalidade],
  );

  const alternarFav = (id) => {
    setFavMarcados((prev) => {
      const proximo = new Set(prev);
      if (proximo.has(id)) proximo.delete(id);
      else proximo.add(id);
      return proximo;
    });
  };

  const marcarTodosFav = (ligado) => {
    setFavMarcados(ligado ? new Set(idsFav) : new Set());
  };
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

      {m?.pode_gerar ? (
        <section className="completar-surpresinhas">
          <p className="rotulo">
            Completar com surpresinhas
            <Tip texto="Gera jogos simples, com o mínimo de dezenas da modalidade. Não repete um jogo que já está no carrinho. O total, com Teimosinha, não passa do teto informado." />
          </p>
          <p className="ajuda">
            Jogos simples ({m.min_dezenas} dezenas). O valor nunca passa do teto.
          </p>
          <label className="rotulo" htmlFor="teto-surpresinha">
            Teto (R$)
            <Tip texto="Valor máximo do carrinho, já com Teimosinha. Ex.: teto R$ 18,00 na Mega da Virada simples cabe 3 jogos de R$ 6,00." />
          </label>
          <input
            id="teto-surpresinha"
            type="number"
            min={0.01}
            step={0.01}
            value={s.tetoSurpresinha}
            data-tip="O carrinho pode chegar neste valor, sem ultrapassar."
            onChange={(ev) => s.setTetoSurpresinha(ev.target.value === "" ? "" : Number(ev.target.value))}
          />
          <div className="opcao-completar">
            <p className="rotulo">Até o valor informado</p>
            <p className="ajuda">Inclui surpresinhas enquanto o próximo jogo ainda couber no teto.</p>
            <button
              type="button"
              className="btn azul"
              data-tip="Gera surpresinhas simples até o carrinho chegar perto do teto, sem ultrapassar."
              onClick={() => void s.completarCarrinho("valor")}
            >
              Completar até o valor
            </button>
          </div>
          <div className="opcao-completar">
            <label className="rotulo" htmlFor="qtd-completar">
              Quantidade de jogos
              <Tip texto="Se o carrinho tem 3 jogos e você pede 10, nascem até 7 surpresinhas. Se o teto acabar antes, o programa para." />
            </label>
            <input
              id="qtd-completar"
              type="number"
              min={1}
              max={500}
              value={s.qtdCompletar}
              data-tip="Quantos jogos o carrinho deve ter no total."
              onChange={(ev) => s.setQtdCompletar(Number(ev.target.value))}
            />
            <button
              type="button"
              className="btn azul"
              data-tip="Gera surpresinhas simples até essa quantidade, sem passar do teto."
              onClick={() => void s.completarCarrinho("quantidade")}
            >
              Completar até a quantidade
            </button>
          </div>
        </section>
      ) : null}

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
        <Tip texto="Cada linha é uma aposta. A estrela grava esse jogo nos favoritos. Se o mesmo jogo estiver em outro carrinho, a estrela acende lá também." />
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
              <EstrelaFavorito ligado={item.favorito} onClick={() => void s.alternarFavoritoJogo(i)} />
            </li>
          ))
          : <li className="vazio">Nenhum jogo ainda. Marque o volante e toque em Colocar no carrinho.</li>}
      </ul>
      <div className="acoes-carrinho">
        <button type="button" className="btn claro" data-tip="Apaga só o jogo destacado na lista. Se nada estiver selecionado, o programa avisa." onClick={s.removerSelecionado}>
          Remover selecionado
        </button>
        <button type="button" className="btn claro" data-tip="Apaga todos os jogos do carrinho, depois de confirmar." onClick={s.esvaziar}>
          Esvaziar
        </button>
      </div>

      {s.favoritosDaModalidade?.length ? (
        <details className="mais" open>
          <summary data-tip="Apostas que você marcou com a estrela. Marque várias e use os botões, ou o ícone no fim da linha.">
            Favoritos desta modalidade ({s.favoritosDaModalidade.length})
          </summary>
          <BarraFavoritos
            ids={idsFav}
            marcados={favMarcados}
            onMarcarTodos={marcarTodosFav}
            onAdicionar={() => s.adicionarFavoritosAoCarrinho(escolhidosFav)}
            onExcluir={() => {
              void s.excluirFavoritosSalvos(escolhidosFav.map((item) => item.id)).then((n) => {
                if (n) setFavMarcados(new Set());
              });
            }}
          />
          <ul className="lista inspecao-jogos lista-favs">
            {s.favoritosDaModalidade.map((item) => (
              <FavoritoLinha
                key={item.id}
                item={item}
                modalidade={m}
                marcado={favMarcados.has(item.id)}
                onMarcar={alternarFav}
                onAdicionar={(fav) => s.adicionarFavoritoAoCarrinho(fav)}
                onExcluir={(id) => void s.excluirFavoritoSalvo(id)}
              />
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
