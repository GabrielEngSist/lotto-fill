import { useCallback, useEffect, useMemo, useState } from "react";
import { api } from "../api/client.js";
import { EstrelaFavorito } from "../components/EstrelaFavorito.jsx";
import { Pills } from "../components/Pills.jsx";
import { Tip } from "../components/Tip.jsx";
import { jogoEhFavorito, pad } from "../lib/format.js";

const SERIE_COMPLETA = new Set([
  "lotofacil",
  "lotofacil-independencia",
  "mega-sena",
  "mega-da-virada",
  "quina",
  "quina-sao-joao",
]);

function Barras({ itens, cor, rotuloValor }) {
  const max = Math.max(...itens.map((i) => i.valor), 1);
  return (
    <div className="grafico-barras" role="img" aria-label="Gráfico de barras">
      {itens.map((item) => (
        <div key={item.rotulo} className="barra-col" title={`${item.rotulo}: ${item.valor}`}>
          <span className="barra-valor">{rotuloValor ? rotuloValor(item.valor) : item.valor}</span>
          <div className="barra-trilho">
            <div
              className="barra"
              style={{ height: `${(item.valor / max) * 100}%`, background: cor || "var(--azul)" }}
            />
          </div>
          <span className="barra-rotulo">{item.rotulo}</span>
        </div>
      ))}
    </div>
  );
}

function CurvaNormal({ dezenas, normal, cor }) {
  if (!normal?.curva?.length) {
    return <p className="ajuda">Ainda não há concursos suficientes para a curva.</p>;
  }
  const w = 640;
  const h = 220;
  const padL = 28;
  const padR = 12;
  const padT = 12;
  const padB = 28;
  const xs = dezenas.map((d) => d.numero);
  const xMin = Math.min(...xs);
  const xMax = Math.max(...xs);
  const densMax = Math.max(
    ...dezenas.map((d) => d.densidade || 0),
    ...normal.curva.map((p) => p.y),
    0.0001,
  );
  const X = (x) => padL + ((x - xMin) / (xMax - xMin || 1)) * (w - padL - padR);
  const Y = (y) => padT + (1 - y / densMax) * (h - padT - padB);
  const barras = dezenas.map((d) => {
    const bw = (w - padL - padR) / Math.max(dezenas.length, 1);
    return { x: X(d.numero) - bw * 0.35, y: Y(d.densidade || 0), w: bw * 0.7, h: Y(0) - Y(d.densidade || 0), n: d.numero };
  });
  const dPath = normal.curva
    .map((p, i) => `${i ? "L" : "M"} ${X(p.x).toFixed(1)} ${Y(p.y).toFixed(1)}`)
    .join(" ");
  return (
    <svg className="grafico-svg" viewBox={`0 0 ${w} ${h}`} role="img" aria-label="Distribuição normal dos números">
      {barras.map((b) => (
        <rect key={b.n} x={b.x} y={b.y} width={b.w} height={Math.max(b.h, 0)} fill={cor || "#005ca9"} opacity="0.28" />
      ))}
      <path d={dPath} fill="none" stroke={cor || "#005ca9"} strokeWidth="2.4" />
      <line x1={padL} y1={h - padB} x2={w - padR} y2={h - padB} stroke="#c5d0dc" />
      <text x={X(xMin)} y={h - 8} fontSize="11" fill="#5b6775">{xMin}</text>
      <text x={X(normal.media) - 10} y={h - 8} fontSize="11" fill="#003b70">μ {normal.media.toFixed(1)}</text>
      <text x={X(xMax) - 12} y={h - 8} fontSize="11" fill="#5b6775">{xMax}</text>
    </svg>
  );
}

export function Estatisticas({ s }) {
  const [chave, setChave] = useState(s.modalidade?.chave || "lotofacil");
  const [dados, setDados] = useState(null);
  const [erro, setErro] = useState("");
  const [carregando, setCarregando] = useState(false);
  const [atualizando, setAtualizando] = useState(false);

  const cor = useMemo(
    () => s.modalidades.find((m) => m.chave === chave)?.cor || "#005ca9",
    [chave, s.modalidades],
  );

  const carregar = useCallback(async (mod) => {
    setCarregando(true);
    setErro("");
    try {
      const saida = await api.estatisticas(mod);
      setDados(saida);
    } catch (err) {
      setErro(err.message || "Não li as estatísticas.");
      setDados(null);
    } finally {
      setCarregando(false);
    }
  }, []);

  useEffect(() => {
    void carregar(chave);
  }, [chave, carregar]);

  const atualizar = useCallback(async () => {
    setAtualizando(true);
    setErro("");
    const todos = SERIE_COMPLETA.has(chave);
    try {
      await api.atualizarEstatisticas({
        modalidade: chave,
        quantidade: todos ? 0 : 200,
      });
      await carregar(chave);
    } catch (err) {
      setErro(err.message || "Não atualizei os concursos.");
    } finally {
      setAtualizando(false);
    }
  }, [carregar, chave]);

  const faixas = (dados?.jogador?.faixas || []).filter((f) => f.quantidade);
  const barrasAcertos = (faixas.length ? faixas : dados?.jogador?.faixas || []).map((f) => ({
    rotulo: String(f.acertos),
    valor: f.quantidade,
  }));
  const barrasDezenas = (dados?.dezenas || []).map((d) => ({
    rotulo: pad(d.numero, 2),
    valor: d.vezes,
  }));

  return (
    <main className="pagina-dados">
      <Pills
        modalidades={s.modalidades}
        ativa={chave}
        onEscolher={setChave}
        ajuda="Escolha o concurso. Os gráficos usam o que já está no banco local desta família (Lotofácil e Independência entram juntas)."
        dica="Trocar aqui não esvazia o carrinho da Loterias. Carrinhos salvos de outras modalidades ficam de fora desta tela."
      />
      <section className="card">
        <h2>Estatísticas</h2>
        <p className="ajuda">
          Frequência dos seus acertos nos concursos gravados, números que mais saíram e jogos montados com os mais frequentes.
        </p>
        <div className="linha">
          <button type="button" className="btn azul" disabled={atualizando} onClick={atualizar}>
            {atualizando
              ? "Baixando concursos…"
              : SERIE_COMPLETA.has(chave)
                ? "Baixar concursos faltantes"
                : "Buscar últimos 200 concursos"}
          </button>
        </div>
        {erro && <p className="ajuda aviso-erro">{erro}</p>}
        {carregando && !dados && <p className="ajuda">Lendo o banco local…</p>}
      </section>

      {dados && (
        <>
          <section className="card">
            <h3>Seu histórico</h3>
            <p className="ajuda">
              {dados.jogador.jogos
                ? `${dados.jogador.jogos} jogo(s) salvos × ${dados.jogador.concursos} concurso(s) = ${dados.jogador.confrontos} confronto(s).`
                : "Nenhum jogo salvo desta modalidade. Grave um carrinho em Meus dados para ver a sua média."}
            </p>
            <p className="preco">{dados.jogador.media.toFixed(2).replace(".", ",")} acertos</p>
            <p className="por-cota">Média do jogador por confronto</p>
            {barrasAcertos.some((b) => b.valor) ? (
              <>
                <p className="rotulo">Frequência de acertos</p>
                <Barras itens={barrasAcertos} cor={cor} />
              </>
            ) : null}
          </section>

          <section className="card">
            <h3>Números que mais saíram</h3>
            <p className="ajuda">
              {dados.concursos
                ? `${dados.concursos} concurso(s) no banco local` +
                  (dados.primeiro && dados.ultimo ? ` · ${dados.primeiro} ao ${dados.ultimo}` : "") +
                  "."
                : "Ainda não há concursos desta modalidade no banco. Use o botão acima."}
            </p>
            {barrasDezenas.length ? <Barras itens={barrasDezenas} cor={cor} /> : null}
            {dados.mais_sairam?.length ? (
              <p className="ajuda">
                Mais frequentes: {dados.mais_sairam.slice(0, 10).map((d) => `${pad(d.numero, 2)} (${d.vezes}×)`).join(" · ")}
              </p>
            ) : null}
          </section>

          <section className="card">
            <h3>
              Distribuição dos números
              <Tip texto="Cada dezena sorteada vira uma marca (na Lotofácil, 200 concursos × 15 dezenas = 3.000 marcas). A barra de um número é a densidade empírica: vezes que ele saiu ÷ total de marcas. A linha é a normal N(μ, σ) ajustada a essas marcas, não a chance de a Caixa sortear aquele número no próximo concurso." />
            </h3>
            <p className="ajuda">
              Barras: densidade empírica de cada dezena.
              <Tip texto="Densidade empírica = (quantas vezes a dezena saiu) ÷ (todas as marcas). Ex.: se o 05 saiu 131 vezes em 3.000 marcas, a barra vale 131/3000 ≈ 4,4%. A altura é comparável à da curva, que também está em densidade (não em contagem bruta)." />
              {" "}Linha: normal N(μ, σ) ajustada aos números sorteados.
              <Tip texto="A linha é a fórmula da densidade normal: (1 / (σ√(2π))) × e elevado a −½((x − μ) / σ)². μ e σ vêm da amostra. Desenhamos 80 pontos entre o menor e o maior número da modalidade (1 a 25 na Lotofácil) e ligamos. Se σ = 0 (todos os números iguais), a curva não aparece." />
            </p>
            {dados.normal ? (
              <p className="ajuda">
                <span data-tip="Média aritmética de todas as marcas: soma dos números sorteados ÷ quantidade de marcas. Ex.: marcas 1, 13 e 25 → μ = (1+13+25)/3 = 13. Na Lotofácil o centro do volante é 13; um μ perto disso só diz que os sorteios não puxaram para um canto da faixa.">
                  μ = {dados.normal.media.toFixed(2).replace(".", ",")}
                </span>
                {" · "}
                <span data-tip="Desvio padrão amostral: raiz quadrada de Σ(x − μ)² / (n − 1). Mede o espalhamento em torno da média. Na Lotofácil (1–25) um σ perto de 7 é o esperado de um sorteio bem espalhado; σ pequeno significaria números concentrados no meio da faixa.">
                  σ = {dados.normal.desvio.toFixed(2).replace(".", ",")}
                </span>
                {" · "}
                <span data-tip="n é o total de marcas (cada dezena de cada concurso, inclusive o 2º sorteio da Dupla Sena). A média usa n no denominador; o desvio usa n − 1 (correção amostral). Precisamos de pelo menos 2 marcas para calcular σ.">
                  {dados.normal.amostras} marcas
                </span>
                .
              </p>
            ) : null}
            <div
              data-tip="Barras claras: quanto cada dezena apareceu de fato. Linha: o chapéu da normal centrado em μ. Se a linha acompanha o miolo das barras, as marcas se comportam como uma nuvem em torno da média. Isso não prevê o próximo concurso — o sorteio oficial trata cada dezena com a mesma chance."
            >
              <CurvaNormal dezenas={dados.dezenas || []} normal={dados.normal} cor={cor} />
            </div>
          </section>

          <section className="card">
            <h3>Jogos mais prováveis nesta amostra</h3>
            <p className="ajuda">
              Montados com os números que mais saíram nos concursos buscados. Não é garantia de prêmio — só o recorte do histórico local. A estrela guarda o jogo nos favoritos.
            </p>
            {!dados.sugeridos?.length && <p className="ajuda">Falta histórico de dezenas para sugerir jogos.</p>}
            <ul className="lista-salvos">
              {(dados.sugeridos || []).map((jogo, i) => {
                const volante = {
                  identificador: jogo.identificador,
                  dezenas: jogo.dezenas,
                  extras: {},
                };
                return (
                  <li key={jogo.identificador || i} className="jogo-linha jogo-sugerido">
                    <div>
                      <p className="salvo-nome">Jogo {String(i + 1).padStart(2, "0")}</p>
                      <p className="ajuda">
                        {jogo.dezenas.map((n) => pad(n, 2)).join("  ")}
                        {jogo.soma_frequencia ? ` · soma das frequências ${jogo.soma_frequencia}` : ""}
                      </p>
                    </div>
                    <EstrelaFavorito
                      ligado={jogoEhFavorito(s.favoritosSalvos, chave, volante)}
                      onClick={() => void s.alternarFavoritoDeJogo(
                        volante,
                        chave,
                        `Mais provável ${String(i + 1).padStart(2, "0")}`,
                      )}
                    />
                  </li>
                );
              })}
            </ul>
          </section>
        </>
      )}
    </main>
  );
}
