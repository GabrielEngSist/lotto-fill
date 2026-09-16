import { MESES } from "../lib/format.js";
import { GradeBolas } from "./GradeBolas.jsx";
import { Tip } from "./Tip.jsx";

export function Volante({ s }) {
  const m = s.modalidade;
  if (!m) return null;
  const extra = m.extra;
  const semGrade = extra === "colunas" || extra === "loteca";
  return (
    <section className="card volante">
      <div className="card-cab">
        <h2 style={{ color: m.cor }}>{m.nome}</h2>
        <p className="ajuda">
          {m.descricao_faixa}{m.pode_gerar ? "" : ". Importe uma planilha; este concurso não gera Surpresinha."}
        </p>
      </div>

      <label className="rotulo" htmlFor="dez-volante">
        Dezenas neste jogo
        <Tip texto="Quantos números este volante vai ter. Na Lotofácil o simples é 15; 16 ou mais custa mais e aumenta a chance. A Surpresinha usa este valor." />
      </label>
      <p className="ajuda">A Surpresinha usa esta quantidade. O mínimo e o máximo mudam com o concurso.</p>
      <input
        id="dez-volante"
        type="number"
        min={m.min_dezenas}
        max={m.max_dezenas}
        value={s.dezVolante}
        data-tip="Exemplo na Lotofácil: 15 é o jogo mais barato. 16, 17… até 20 deixam o volante maior."
        onChange={(ev) => s.setDezVolante(Number(ev.target.value))}
      />

      {extra === "mes" && (
        <>
          <label className="rotulo" htmlFor="mes">
            Mês da sorte
            <Tip texto="Obrigatório no Dia de Sorte, além das 7 dezenas. Escolha o mês que vai no volante." />
          </label>
          <select id="mes" value={s.mes} onChange={(ev) => s.setMes(Number(ev.target.value))}>
            {MESES.map((nome, i) => (
              <option key={nome} value={i + 1}>{nome}</option>
            ))}
          </select>
          <p className="ajuda">Obrigatório no Dia de Sorte, além das dezenas.</p>
        </>
      )}
      {extra === "time" && (
        <>
          <label className="rotulo" htmlFor="time">
            Time do coração (1 a 80)
            <Tip texto="Número do time na tabela oficial da Timemania, de 1 a 80. Vai junto com as 10 dezenas." />
          </label>
          <input
            id="time"
            type="number"
            min={1}
            max={80}
            value={s.time}
            data-tip="Use o código do time (1 a 80), não o nome."
            onChange={(ev) => s.setTime(Number(ev.target.value))}
          />
        </>
      )}
      {extra === "trevos" && (
        <>
          <p className="rotulo">
            Trevos (escolha 2)
            <Tip texto="A +Milionária pede 2 trevos de 1 a 6, além das 6 dezenas. Clique em dois números." />
          </p>
          <GradeBolas min={1} max={6} largura={1} marcadas={s.trevos} onToggle={s.toggleTrevo} cor={m.cor} />
        </>
      )}

      {semGrade ? (
        <p className="ajuda">
          Neste concurso não há volante de bolinhas. Importe uma planilha CSV ou use Mais jogos, se a Surpresinha estiver disponível.
          <Tip texto="Super Sete usa colunas de dígitos e Loteca usa 1, X ou 2. O jeito mais simples é importar um CSV no formato do programa." />
        </p>
      ) : (
        <GradeBolas
          min={m.dezena_min}
          max={m.dezena_max}
          largura={m.largura_digitos}
          marcadas={s.selecionados}
          onToggle={s.toggleDezena}
          cor={m.cor}
        />
      )}
      <p className="status">{s.statusVolante}</p>

      <label className="rotulo" htmlFor="digitados">
        Ou digite os números
        <Tip texto="Cole ou digite as dezenas separadas por espaço, vírgula ou ponto e vírgula. Depois clique em Marcar para pintar o volante." />
      </label>
      <p className="ajuda">Exemplo Lotofácil (15 números): 01 05 07 09 11 12 15 16 18 20 21 22 23 24 25</p>
      <div className="linha">
        <input
          id="digitados"
          type="text"
          placeholder="01 05 12 15 18"
          value={s.digitados}
          data-tip="Aceita 01 05 12 ou 1 5 12. Números fora da faixa do concurso são ignorados."
          onChange={(ev) => s.setDigitados(ev.target.value)}
        />
        <button type="button" className="btn azul" data-tip="Pinta no volante os números que você digitou. Substitui a marcação atual." onClick={s.marcarDigitados}>
          Marcar
        </button>
      </div>

      <div className="acoes">
        <button type="button" className="btn azul" data-tip="Escolhe as dezenas ao acaso, na quantidade do campo acima. O jogo ainda não vai para o carrinho: confira e clique em Colocar no carrinho." onClick={() => s.surpresinha().catch((e) => alert(e))}>
          Surpresinha
        </button>
        <button type="button" className="btn claro" data-tip="Apaga as dezenas marcadas neste volante. Os jogos que já estão no carrinho continuam lá." onClick={s.limparVolante}>
          Limpar volante
        </button>
        <button type="button" className="btn laranja" data-tip="Guarda o volante atual no carrinho e limpa as bolinhas para o próximo jogo. Dá para repetir várias vezes." onClick={s.colocarCarrinho}>
          Colocar no carrinho
        </button>
      </div>

      <div className="caixa-csv">
        <strong>
          Já tem uma planilha CSV?{" "}
          <Tip texto="O arquivo precisa das colunas Jogo, D1, D2… e Numeros. O Excel brasileiro (ponto e vírgula) também vale. Super Sete e Loteca entram por aqui." />
        </strong>
        <p className="ajuda">Os jogos do arquivo entram no carrinho para você inspecionar. Só grava em Meus dados se clicar em Salvar carrinho ou enviar com “Salvar como favorito” marcado.</p>
        <label className="btn escuro arquivo" data-tip="Lê um CSV da pasta do computador e coloca os jogos no carrinho desta tela. Não salva ainda em Meus dados.">
          Importar CSV
          <input
            type="file"
            accept=".csv,.txt"
            hidden
            onChange={(ev) => {
              const arquivo = ev.target.files?.[0];
              if (arquivo) s.importarCsv(arquivo);
              ev.target.value = "";
            }}
          />
        </label>
      </div>
    </section>
  );
}
