import { MESES, reais } from "../lib/format.js";
import { GradeBolas } from "./GradeBolas.jsx";
import { Tip } from "./Tip.jsx";

function RegrasPremio({ regras }) {
  if (!regras) return null;
  const titulo = regras.concurso_especial
    ? `${regras.nome} · concurso ${regras.concurso} (especial)`
    : regras.final_0
      ? `${regras.nome} · concurso ${regras.concurso} (final 0)`
      : `${regras.nome}${regras.concurso ? ` · concurso ${regras.concurso}` : ""}`;
  return (
    <>
      <h3>Regras de premiação — {titulo}</h3>
      <ul className="regras-lista">
        {(regras.regras || []).map((r) => <li key={r}>{r}</li>)}
      </ul>
      {regras.arrecadacao_formatada && (
        <p className="ajuda">
          Prêmio informado (1ª faixa): <strong>{regras.premio_informado_formatado || regras.premio_atual_formatado}</strong>
          {" "}· prêmio bruto {regras.premio_bruto_formatado}
          {" "}· arrecadação estimada <strong>{regras.arrecadacao_formatada}</strong>
          {" "}({regras.pct_arrecadacao_formatada} da arrecadação vai ao prêmio bruto).
        </p>
      )}
      {regras.observacao && <p className="ajuda">{regras.observacao}</p>}
      {(regras.passos || []).length > 0 && (
        <div className="tabela-scroll">
          <table>
            <thead>
              <tr>
                <th>Faixa / etapa</th>
                <th>Regra</th>
                <th className="dir">Ganhadores (piso)</th>
                <th className="dir">Bolão da faixa</th>
                <th className="dir">Prêmio por ganhador</th>
              </tr>
            </thead>
            <tbody>
              {regras.passos.map((p, i) => (
                <tr key={`${p.descricao}-${i}`}>
                  <td>{p.descricao || ""}</td>
                  <td>{p.regra || ""}</td>
                  <td className="dir">{p.ganhadores_formatado || "—"}</td>
                  <td className="dir">{p.fatia_formatada || "—"}</td>
                  <td className="dir">{p.premio_formatado || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  );
}

function DetalheEstimativa({ item }) {
  const est = item.detalhe || {};
  const linhasConf = est.conferencia?.linhas || [];
  const linhasHist = est.realizado?.linhas || [];
  const linhas = linhasConf.length ? linhasConf : linhasHist;
  if (!linhas.length) {
    return <p className="ajuda detalhe-jogo">Sem faixa contemplada para detalhar.</p>;
  }
  const totalProj = est.conferencia?.total_formatado || est.projetado_formatado;
  return (
    <>
      <div className="tabela-scroll">
        <table className="detalhe-jogo">
          <thead>
            <tr>
              <th>Faixa contemplada</th>
              <th className="dir">Prêmios</th>
              <th className="dir">Prêmio médio da faixa</th>
              <th className="dir">Projeção</th>
            </tr>
          </thead>
          <tbody>
            {linhas.map((l) => (
              <tr key={l.descricao}>
                <td>{l.descricao}</td>
                <td className="dir">{l.quantidade_formatada || l.quantidade_media_formatada || l.quantidade}</td>
                <td className="dir">{l.premio_medio_formatado || l.premio_unitario || ""}</td>
                <td className="dir">{l.projetado_formatado || l.total_medio_formatado || ""}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {totalProj && <p className="ganho">Projeção deste jogo {totalProj}</p>}
      {!linhasConf.length && est.realizado?.concursos && (
        <p className="ajuda">Este jogo foi contemplado em {est.realizado.concursos} concurso(s) da série. A projeção é quantidade de prêmios × valor da faixa (11 acertos = R$ 7,00), sem dividir pelos concursos da média.</p>
      )}
      {linhasConf.length > 0 && (
        <p className="ajuda">Projeção desta conferência: prêmios deste concurso × valor da faixa (11 = R$ 7,00, 12 = R$ 14,00, 13 = R$ 35,00; 14 e 15 pelo restante do prêmio atual).</p>
      )}
    </>
  );
}

export function Conferir({ s }) {
  const m = s.modalidade;
  if (!m) return null;
  const extra = m.extra;
  const segundo = m.chave === "dupla-sena";
  const temProj = Boolean(s.medias.length || s.estimativa);
  const cotas = s.cotasAtuais;
  const mostrarPainel = Boolean(s.conferencia || s.estimativa);
  const resumo = (s.conferencia?.resumo_faixas || []).filter((f) => f.quantidade);
  const totalConf = Number(s.conferencia?.total) || 0;
  const totalGanho = temProj
    ? `Projeção ${reais(s.somaProj)}${cotas > 1 ? " por cota" : ""}`
    : (s.conferencia
      ? `Total ${s.conferencia.total_formatado}${cotas > 1 ? ` · ${reais(totalConf / cotas)} por cota` : ""}`
      : "");

  return (
    <section className="card resultado">
      <div className="card-cab">
        <h2>Conferir resultado</h2>
        <p className="ajuda">Informe o número do concurso já sorteado. O programa busca as dezenas e o rateio na Caixa e compara com os jogos do carrinho.</p>
      </div>
      <label className="rotulo" htmlFor="num-concurso">
        Número do concurso
        <Tip texto="É o número do sorteio (ex.: 3230 na Lotofácil), não o da modalidade. Se a Caixa ainda não publicou, o volante amarelo abaixo fica livre para você marcar." />
      </label>
      <div className="linha">
        <input
          id="num-concurso"
          type="number"
          min={1}
          placeholder="em branco = o último"
          value={s.numConcurso}
          data-tip="Número oficial do concurso. Vazio busca o último sorteado na API da modalidade."
          onChange={(ev) => s.setNumConcurso(ev.target.value)}
        />
        <button type="button" className="btn azul" data-tip="Consulta a API da Caixa e preenche o volante do resultado e a tabela de rateio. Sem número, usa o último concurso." onClick={() => s.buscarResultado().catch((e) => alert(e))}>
          Buscar resultado
        </button>
        <button type="button" className="btn laranja" data-tip="Compara cada jogo do carrinho com as dezenas do volante amarelo e soma os prêmios pelo rateio publicado." onClick={() => s.conferirJogos().catch((e) => alert(e))}>
          Conferir jogos
        </button>
      </div>
      <p className="ajuda">{s.statusResultado}</p>

      {extra === "mes" && (
        <>
          <label className="rotulo" htmlFor="mes-sorteio">
            Mês sorteado
            <Tip texto="Preenchido pela Caixa quando existir. Se não houver resultado, escolha o mês do sorteio." />
          </label>
          <select id="mes-sorteio" value={s.mesSorteio} onChange={(ev) => s.setMesSorteio(Number(ev.target.value))}>
            {MESES.map((nome, i) => (
              <option key={nome} value={i + 1}>{nome}</option>
            ))}
          </select>
        </>
      )}
      {extra === "time" && (
        <>
          <label className="rotulo" htmlFor="time-sorteio">
            Time sorteado (1 a 80)
            <Tip texto="A API da Caixa manda o nome do time. Se você souber o código da tabela (1 a 80), preencha para conferir o Time do Coração." />
          </label>
          <input
            id="time-sorteio"
            type="number"
            min={1}
            max={80}
            value={s.timeSorteio}
            onChange={(ev) => s.setTimeSorteio(ev.target.value)}
          />
          <p className="ajuda">{s.timeNome ? `Time publicado: ${s.timeNome}` : ""}</p>
        </>
      )}
      {extra === "trevos" && (
        <>
          <p className="rotulo">Trevos sorteados</p>
          <GradeBolas min={1} max={6} largura={1} marcadas={s.trevosSorteio} onToggle={s.toggleTrevoSorteio} marcadaClass="sorteada" />
        </>
      )}

      <p className="rotulo">
        Volante do resultado
        <Tip texto="Reservado para o sorteio. Se a API não achar o concurso, marque aqui as dezenas sorteadas para conferir os acertos mesmo sem rateio." />
      </p>
      {extra === "loteca" && (
        <p className="ajuda">Loteca não tem volante de dezenas. A conferência automática fica só para concursos com bolinhas.</p>
      )}
      {extra === "colunas" && (
        <div className="linha">
          {s.colunasSorteio.map((val, i) => (
            <input
              key={i}
              type="number"
              min={0}
              max={9}
              value={val}
              onChange={(ev) => {
                const copia = [...s.colunasSorteio];
                copia[i] = ev.target.value;
                s.setColunasSorteio(copia);
              }}
            />
          ))}
        </div>
      )}
      {extra !== "loteca" && extra !== "colunas" && (
        <GradeBolas
          min={m.dezena_min}
          max={m.dezena_max}
          largura={m.largura_digitos}
          marcadas={s.sorteio}
          onToggle={(n) => s.toggleSorteio(n, false)}
          marcadaClass="sorteada"
        />
      )}
      <p className="status">{s.statusSorteio}</p>
      {segundo && (
        <>
          <p className="rotulo">2º sorteio (Dupla Sena)</p>
          <GradeBolas
            min={m.dezena_min}
            max={m.dezena_max}
            largura={m.largura_digitos}
            marcadas={s.sorteio2}
            onToggle={(n) => s.toggleSorteio(n, true)}
            marcadaClass="sorteada"
          />
        </>
      )}

      {mostrarPainel && (
        <div className="painel-conf">
          {s.conferencia && (
            <>
              <RegrasPremio regras={s.conferencia.regras} />
              <h3>Rateio e acertos</h3>
              {!s.conferencia.tem_rateio && (
                <p className="ajuda">Sem rateio publicado: os acertos vêm do volante. Informe o prêmio atual para projetar o valor.</p>
              )}
              <div className="tabela-scroll">
                <table>
                  <thead>
                    <tr>
                      <th>Faixa</th>
                      <th className="dir">Seus prêmios</th>
                      <th className="dir">Valor</th>
                      <th className="dir">Soma</th>
                    </tr>
                  </thead>
                  <tbody>
                    {resumo.length ? resumo.map((f) => (
                      <tr key={f.descricao}>
                        <td>{f.descricao}{f.acumulou ? " (acumulou)" : ""}</td>
                        <td className="dir">{f.quantidade}</td>
                        <td className="dir">{f.valor_unitario_formatado}</td>
                        <td className="dir">{f.total_formatado}</td>
                      </tr>
                    )) : (
                      <tr><td colSpan={4}>Nenhuma faixa contemplada.</td></tr>
                    )}
                  </tbody>
                </table>
              </div>
            </>
          )}
          <h3>Jogos contemplados</h3>
          <p className="ajuda">Só entram jogos que bateram faixa <b>neste concurso</b> (na Lotofácil, 11 acertos ou mais). Quem só pontuou em sorteios antigos da média não aparece.</p>
          <div className="tabela-scroll">
            <table className="lista-conf">
              <thead>
                <tr>
                  <th>#</th>
                  <th>Jogo</th>
                  <th>Acertos</th>
                  <th>Faixas</th>
                  <th className="dir">{temProj ? "Projeção" : "Valor"}</th>
                </tr>
              </thead>
              <tbody>
                {s.linhasTabela.length ? s.linhasTabela.map((item) => {
                  const aberta = s.confAberta === item.chave;
                  const extraA = item.acertos2 != null ? ` · 2º ${item.acertos2}` : "";
                  return (
                    <FragmentLinha
                      key={item.chave}
                      item={item}
                      extraA={extraA}
                      aberta={aberta}
                      onToggle={() => s.setConfAberta(aberta ? null : item.chave)}
                    />
                  );
                }) : (
                  <tr><td colSpan={5}>Nenhum jogo contemplado.</td></tr>
                )}
              </tbody>
            </table>
          </div>
          <p className="ganho">{totalGanho}</p>
        </div>
      )}

      <div className="estimativa">
        <p className="rotulo">
          Estimativa pela média dos últimos concursos
          <Tip texto="Busca os últimos N sorteios, tira a média de ganhadores e da fatia de cada faixa (quanto da premiação foi para 15, 14, 13…) e estima o valor do volante que você marcou à esquerda." />
        </p>
        <p className="ajuda">
          O campo <b>Até o concurso</b> é o último sorteio publicado (ex.: 3779). A estimativa vale para o <b>concurso atual</b> seguinte (3780). Se esse concurso for da Independência, da Mega da Virada ou da Quina de São João, as fatias especiais entram no cálculo. O histórico só informa a quantidade média de ganhadores. Na Lotofácil comum, 11/12/13 são fixos; 14 e 15 recebem percentual do restante (62% para 15, ou 72% se termina em 0; na Independência, 87% para 15). Informe o prêmio atual da 1ª faixa. Resultados já consultados ficam salvos neste navegador e não são baixados de novo.
        </p>
        <div className="linha">
          <label>
            Últimos concursos
            <input
              type="number"
              min={1}
              max={40}
              value={s.histN}
              data-tip="Quantos sorteios entram na média. Ex.: 10 = os 10 mais recentes."
              onChange={(ev) => s.setHistN(Number(ev.target.value))}
            />
          </label>
          <label>
            Até o concurso
            <input
              type="number"
              min={1}
              placeholder="em branco = o último"
              value={s.histUltimo}
              data-tip="Último sorteio da série. Em branco, busco o mais recente na Caixa. O concurso atual da estimativa é esse número + 1 (3779 → 3780)."
              onChange={(ev) => s.setHistUltimo(ev.target.value)}
            />
          </label>
          <label>
            Prêmio atual (1ª faixa)
            <input
              type="text"
              inputMode="decimal"
              placeholder="Ex.: 1.500.000,00"
              value={s.histPremio}
              data-tip="Cole a estimativa da 1ª faixa da Caixa (15 acertos, sena, quina…). Eu reverto esse valor para a arrecadação e aplico as regras oficiais. Aceita 1500000 ou 1.500.000,00."
              onChange={(ev) => s.setHistPremio(ev.target.value)}
            />
          </label>
          <button type="button" className="btn azul" data-tip="Calcula ganhadores médios, aplica as fatias no prêmio informado (se houver) e estima o valor do seu volante." onClick={() => s.estimarPremio().catch((e) => alert(e))}>
            Estimar prêmio médio
          </button>
        </div>
        <p className="ajuda">{s.statusEstimativa}</p>
        {s.estimativa && (
          <div className="painel-conf">
            <RegrasPremio regras={s.estimativa.regras} />
            {!s.estimativa.regras?.especializada && (
              <>
                <h3>Ganhadores e fatia {s.estimativa.premio_atual_formatado ? `sobre ${s.estimativa.premio_atual_formatado}` : "média"}</h3>
                <div className="tabela-scroll">
                  <table>
                    <thead>
                      <tr>
                        <th>Faixa</th>
                        <th>Regra</th>
                        <th className="dir">Ganhadores</th>
                        <th className="dir">Bolão da faixa</th>
                        <th className="dir">Prêmio {cotas > 1 ? "por cota" : "médio"}</th>
                        <th className="dir">Se você entrar{cotas > 1 ? " / cota" : ""}</th>
                      </tr>
                    </thead>
                    <tbody>
                      {s.medias.map((f) => (
                        <tr key={f.descricao}>
                          <td>{f.descricao}</td>
                          <td>{f.regra || "—"}</td>
                          <td className="dir">{f.ganhadores_formatado}</td>
                          <td className="dir">{f.fatia_formatada}</td>
                          <td className="dir">{f.premio_medio_formatado}</td>
                          <td className="dir">{f.premio_se_entrar_formatado}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </>
            )}
            <p className="ajuda">
              {s.estimativa.regras?.especializada
                ? "Na Lotofácil o histórico só entra como quantidade de ganhadores (média arredondada para baixo). O valor de cada faixa segue as regras oficiais sobre o prêmio atual."
                : (s.estimativa.premio_atual_formatado
                  ? `O prêmio informado (${s.estimativa.premio_atual_formatado}) é a 1ª faixa; a arrecadação e as demais faixas saem das regras oficiais.`
                  : "Sem prêmio informado, uso o valor médio histórico de cada faixa.")}
              {cotas > 1 ? ` Cada prêmio (incluindo faixas fixas) está dividido por ${cotas} cotas do bolão.` : ""}
              {" "}A projeção de cada jogo contemplado fica na tabela de conferência; clique na linha para ver os detalhes.
            </p>
          </div>
        )}
      </div>
    </section>
  );
}

function FragmentLinha({ item, extraA, aberta, onToggle }) {
  return (
    <>
      <tr className={`jogo${aberta ? " aberta" : ""}`} onClick={onToggle}>
        <td>{String(item.indice).padStart(2, "0")}</td>
        <td>{item.texto}</td>
        <td>{item.acertos}{extraA}</td>
        <td>{item.faixas}</td>
        <td className="dir">{item.valor}</td>
      </tr>
      {aberta && (
        <tr className="detalhe">
          <td colSpan={5}><DetalheEstimativa item={item} /></td>
        </tr>
      )}
    </>
  );
}
