const MESES = [
  "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
  "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
];

const estado = {
  modalidades: [],
  modalidade: null,
  selecionados: new Set(),
  trevos: new Set(),
  jogos: [],
  selecionadoLista: null,
  sorteio: new Set(),
  sorteio2: new Set(),
  trevosSorteio: new Set(),
  rateio: [],
  timeNome: "",
  conferencia: null,
  estimativa: null,
  confAberta: null,
};

const CACHE_RESULTADOS = "lottofill-resultados-v1";

function chaveCacheResultado(modalidade, numero) {
  return `${modalidade}:${numero}`;
}

function lerCacheResultados() {
  try {
    const bruto = localStorage.getItem(CACHE_RESULTADOS);
    const dados = bruto ? JSON.parse(bruto) : {};
    return dados && typeof dados === "object" ? dados : {};
  } catch {
    return {};
  }
}

function gravarCacheResultados(mapa) {
  try {
    localStorage.setItem(CACHE_RESULTADOS, JSON.stringify(mapa));
  } catch {
    /* quota / modo privado */
  }
}

function guardarResultadoCache(modalidade, dados) {
  if (!dados?.encontrado || !dados.numero) return;
  const mapa = lerCacheResultados();
  mapa[chaveCacheResultado(modalidade, dados.numero)] = dados;
  gravarCacheResultados(mapa);
}

function cacheDaModalidade(modalidade) {
  const prefixo = `${modalidade}:`;
  return Object.entries(lerCacheResultados())
    .filter(([chave, item]) => chave.startsWith(prefixo) && item?.encontrado && item.numero)
    .map(([, item]) => item);
}

const $ = (id) => document.getElementById(id);

function log(msg) {
  const el = $("log");
  el.textContent = el.textContent ? `${el.textContent}\n${msg}` : msg;
  el.scrollTop = el.scrollHeight;
}

function pad(n, largura) {
  return String(n).padStart(largura, "0");
}

async function carregar() {
  const res = await fetch("/api/modalidades");
  estado.modalidades = await res.json();
  const nav = $("concursos");
  nav.innerHTML = "";
  for (const m of estado.modalidades) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "pill";
    btn.textContent = m.nome;
    btn.dataset.chave = m.chave;
    btn.dataset.cor = m.cor;
    btn.style.borderColor = m.cor;
    btn.style.color = m.cor;
    btn.style.background = "#fff";
    btn.setAttribute(
      "data-tip",
      `${m.nome}: ${m.descricao_faixa}. Clique para escolher. Trocar de concurso esvazia o carrinho.`,
    );
    btn.addEventListener("click", () => escolher(m.chave));
    nav.appendChild(btn);
  }
  escolher("lotofacil");
}

function escolher(chave) {
  const m = estado.modalidades.find((x) => x.chave === chave);
  if (!m) return;
  if (estado.jogos.length && estado.modalidade && estado.modalidade.chave !== chave) {
    if (!confirm("O carrinho desta modalidade será esvaziado. Continuar?")) return;
    estado.jogos = [];
  }
  estado.modalidade = m;
  estado.selecionados.clear();
  estado.trevos.clear();
  estado.sorteio.clear();
  estado.sorteio2.clear();
  estado.trevosSorteio.clear();
  estado.rateio = [];
  estado.timeNome = "";
  estado.conferencia = null;
  estado.estimativa = null;
  estado.confAberta = null;
  $("status-resultado").textContent = "Digite o concurso e clique em Buscar resultado.";
  $("painel-conferencia").hidden = true;
  $("painel-estimativa").hidden = true;
  $("status-estimativa").textContent = "";
  $("titulo-modalidade").textContent = m.nome;
  $("titulo-modalidade").style.color = m.cor;
  $("faixa-modalidade").textContent = m.descricao_faixa + (m.pode_gerar ? "" : ". Importe uma planilha; este concurso não gera Surpresinha.");
  $("dez-volante").min = m.min_dezenas;
  $("dez-volante").max = m.max_dezenas;
  $("dez-volante").value = m.min_dezenas;
  $("dez-lote").min = m.min_dezenas;
  $("dez-lote").max = m.max_dezenas;
  $("dez-lote").value = m.min_dezenas;
  if (!$("nome-carrinho").value || $("nome-carrinho").value === "Meu carrinho" ||
      estado.modalidades.some((x) => x.nome === $("nome-carrinho").value)) {
    $("nome-carrinho").value = m.nome;
  }
  for (const btn of document.querySelectorAll(".pill")) {
    const cor = btn.dataset.cor;
    const ativa = btn.dataset.chave === m.chave;
    btn.classList.toggle("ativa", ativa);
    btn.style.borderColor = cor;
    btn.style.background = ativa ? cor : "#fff";
    btn.style.color = ativa ? "#fff" : cor;
  }
  desenharExtras();
  desenharBolas();
  desenharExtrasSorteio();
  desenharSorteio();
  atualizarStatus();
  atualizarCarrinho();
}

function desenharExtras() {
  const box = $("extras");
  box.innerHTML = "";
  const extra = estado.modalidade.extra;
  if (extra === "mes") {
    box.innerHTML = `<label class="rotulo">Mês da sorte
        <span class="tip" tabindex="0" data-tip="Obrigatório no Dia de Sorte, além das 7 dezenas. Escolha o mês que vai no volante.">?</span></label>
      <select id="mes">${MESES.map((n, i) => `<option value="${i + 1}">${n}</option>`).join("")}</select>
      <p class="ajuda">Obrigatório no Dia de Sorte, além das dezenas.</p>`;
  } else if (extra === "time") {
    box.innerHTML = `<label class="rotulo">Time do coração (1 a 80)
        <span class="tip" tabindex="0" data-tip="Número do time na tabela oficial da Timemania, de 1 a 80. Vai junto com as 10 dezenas.">?</span></label>
      <input id="time" type="number" min="1" max="80" value="1" data-tip="Use o código do time (1 a 80), não o nome.">`;
  } else if (extra === "trevos") {
    box.innerHTML = `<p class="rotulo">Trevos (escolha 2)
      <span class="tip" tabindex="0" data-tip="A +Milionária pede 2 trevos de 1 a 6, além das 6 dezenas. Clique em dois números.">?</span></p>
      <div id="trevos" class="bolas"></div>`;
    const t = $("trevos");
    for (let n = 1; n <= 6; n += 1) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "bola";
      b.textContent = String(n);
      b.addEventListener("click", () => {
        if (estado.trevos.has(n)) estado.trevos.delete(n);
        else if (estado.trevos.size < 2) estado.trevos.add(n);
        pintarTrevos();
      });
      t.appendChild(b);
    }
  }
}

function pintarTrevos() {
  const cor = estado.modalidade.cor;
  $("trevos")?.querySelectorAll(".bola").forEach((b, i) => {
    const n = i + 1;
    b.classList.toggle("marcada", estado.trevos.has(n));
    b.style.background = estado.trevos.has(n) ? cor : "";
  });
}

function desenharBolas() {
  const box = $("bolas");
  box.innerHTML = "";
  const m = estado.modalidade;
  if (m.extra === "colunas" || m.extra === "loteca") {
    box.innerHTML = `<p class="ajuda">Neste concurso não há volante de bolinhas. Importe uma planilha CSV ou use Mais jogos, se a Surpresinha estiver disponível.
      <span class="tip" tabindex="0" data-tip="Super Sete usa colunas de dígitos e Loteca usa 1, X ou 2. O jeito mais simples é importar um CSV no formato do programa.">?</span></p>`;
    return;
  }
  for (let n = m.dezena_min; n <= m.dezena_max; n += 1) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "bola";
    b.textContent = pad(n, m.largura_digitos);
    b.addEventListener("click", () => toggle(n));
    box.appendChild(b);
  }
  pintarBolas();
}

function toggle(n) {
  const m = estado.modalidade;
  if (estado.selecionados.has(n)) estado.selecionados.delete(n);
  else if (estado.selecionados.size >= m.max_dezenas) {
    alert(`${m.nome} aceita no máximo ${m.max_dezenas} dezenas.`);
    return;
  } else estado.selecionados.add(n);
  pintarBolas();
  atualizarStatus();
}

function pintarBolas() {
  const cor = estado.modalidade.cor;
  const min = estado.modalidade.dezena_min;
  $("bolas").querySelectorAll(".bola").forEach((b, i) => {
    const n = min + i;
    const on = estado.selecionados.has(n);
    b.classList.toggle("marcada", on);
    b.style.background = on ? cor : "";
  });
}

function atualizarStatus() {
  const m = estado.modalidade;
  const alvo = Number($("dez-volante").value) || m.min_dezenas;
  const marcas = [...estado.selecionados].sort((a, b) => a - b).map((n) => pad(n, m.largura_digitos)).join("  ") || "nenhuma ainda";
  $("status-volante").textContent =
    `Você marcou ${estado.selecionados.size} de ${alvo} (pode de ${m.min_dezenas} a ${m.max_dezenas}):  ${marcas}`;
}

function extrasAtuais() {
  const extra = estado.modalidade.extra;
  if (extra === "mes") return { mes: Number($("mes").value) };
  if (extra === "time") return { time: Number($("time").value) };
  if (extra === "trevos") {
    if (estado.trevos.size !== 2) throw new Error("Escolha 2 trevos para a +Milionária.");
    return { trevos: [...estado.trevos].sort((a, b) => a - b) };
  }
  return {};
}

function limparVolante() {
  estado.selecionados.clear();
  $("digitados").value = "";
  pintarBolas();
  atualizarStatus();
}

function marcarDigitados() {
  const partes = $("digitados").value.replace(/[,;]/g, " ").trim().split(/\s+/).filter(Boolean);
  const nums = partes.map((p) => Number(p));
  if (nums.some((n) => Number.isNaN(n))) {
    alert("Use só números, separados por espaço. Ex.: 01 05 12");
    return;
  }
  estado.selecionados.clear();
  const m = estado.modalidade;
  for (const n of nums) {
    if (n >= m.dezena_min && n <= m.dezena_max && estado.selecionados.size < m.max_dezenas) {
      estado.selecionados.add(n);
    }
  }
  pintarBolas();
  atualizarStatus();
}

async function surpresinha() {
  const m = estado.modalidade;
  if (!m.pode_gerar || m.extra === "colunas" || m.extra === "loteca") {
    alert("Neste concurso use Mais jogos ou importe uma planilha.");
    return;
  }
  const res = await fetch("/api/surpresinha", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      modalidade: m.chave,
      dezenas: Number($("dez-volante").value),
      quantidade: 1,
      existentes: estado.jogos,
    }),
  });
  const dados = await res.json();
  if (!res.ok) {
    alert(dados.erro || "Não consegui gerar o jogo.");
    return;
  }
  const jogo = dados.jogos[0];
  estado.selecionados = new Set(jogo.dezenas);
  if (jogo.extras.mes) $("mes").value = String(jogo.extras.mes);
  if (jogo.extras.time) $("time").value = String(jogo.extras.time);
  if (jogo.extras.trevos) {
    estado.trevos = new Set(jogo.extras.trevos);
    pintarTrevos();
  }
  pintarBolas();
  atualizarStatus();
}

function colocarCarrinho() {
  const m = estado.modalidade;
  if (m.extra === "colunas" || m.extra === "loteca") {
    alert("Importe uma planilha ou use Mais jogos.");
    return;
  }
  if (estado.selecionados.size < m.min_dezenas) {
    alert(`Marque pelo menos ${m.min_dezenas} dezenas (estão ${estado.selecionados.size}).`);
    return;
  }
  let extras;
  try {
    extras = extrasAtuais();
  } catch (err) {
    alert(err.message);
    return;
  }
  const dezenas = [...estado.selecionados].sort((a, b) => a - b);
  const jogo = {
    identificador: dezenas.map((n) => pad(n, m.largura_digitos)).join(""),
    dezenas,
    extras,
  };
  if (estado.jogos.some((j) => chaveJogo(j) === chaveJogo(jogo))) {
    log("Aposta repetida, ignorada.");
    return;
  }
  estado.jogos.push(jogo);
  limparVolante();
  atualizarCarrinho();
  log(`Jogo adicionado. Total no carrinho: ${estado.jogos.length}.`);
}

function textoJogo(jogo, i) {
  const m = estado.modalidade;
  const nums = jogo.dezenas.map((n) => pad(n, m.largura_digitos)).join(" ");
  let extra = "";
  if (jogo.extras?.mes) extra = `  ·  ${MESES[jogo.extras.mes - 1]}`;
  if (jogo.extras?.time) extra = `  ·  time ${jogo.extras.time}`;
  if (jogo.extras?.trevos) extra = `  ·  trevos ${jogo.extras.trevos.join(" ")}`;
  return `${String(i).padStart(2, "0")}  ${nums}${extra}`;
}

function atualizarCarrinho() {
  $("qtd-carrinho").textContent = `${estado.jogos.length} jogo(s)`;
  const lista = $("lista-jogos");
  lista.innerHTML = "";
  estado.jogos.forEach((jogo, i) => {
    const li = document.createElement("li");
    li.textContent = textoJogo(jogo, i + 1);
    if (estado.selecionadoLista === i) li.className = "sel";
    li.addEventListener("click", () => {
      estado.selecionadoLista = i;
      atualizarCarrinho();
    });
    lista.appendChild(li);
  });
  simularSilencioso();
}

function mostrarTotais(dados) {
  $("total").textContent = dados.total;
  const n = dados.cotas || 1;
  $("por-cota").textContent = n === 1
    ? `1 cota · ${dados.por_cota} (só você)`
    : `${n} cotas · ${dados.por_cota} por pessoa`;
}

async function simularSilencioso() {
  if (!estado.jogos.length) {
    $("total").textContent = "R$ 0,00";
    $("por-cota").textContent = `${Math.max(1, Number($("cotas").value) || 1)} cota(s) · R$ 0,00 por pessoa`;
    return;
  }
  const res = await fetch("/api/simular", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload()),
  });
  const dados = await res.json();
  if (res.ok) mostrarTotais(dados);
}

function payload() {
  return {
    modalidade: estado.modalidade.chave,
    teimosinha: Number($("teimosinha").value) || 0,
    cotas: Math.max(1, Number($("cotas").value) || 1),
    nome: $("nome-carrinho").value,
    salvar_favorito: $("salvar-fav").checked,
    jogos: estado.jogos,
  };
}

async function surpresinhaLote(qtd, dez) {
  const res = await fetch("/api/surpresinha", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      modalidade: estado.modalidade.chave,
      dezenas: dez,
      quantidade: qtd,
      existentes: estado.jogos,
    }),
  });
  const dados = await res.json();
  if (!res.ok) {
    alert(dados.erro || "Não consegui gerar os jogos.");
    return;
  }
  estado.jogos.push(...dados.jogos);
  atualizarCarrinho();
  log(`Surpresinha em lote: +${dados.jogos.length} jogo(s).`);
}

async function importarCsv(arquivo) {
  const csv = await arquivo.text();
  const res = await fetch("/api/parse-csv", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      modalidade: estado.modalidade.chave,
      csv,
      nome: arquivo.name,
      existentes: estado.jogos,
    }),
  });
  const dados = await res.json();
  if (!res.ok) {
    alert(dados.erro || "Não li a planilha.");
    return;
  }
  if (dados.erros?.length) alert(dados.erros.slice(0, 8).join("\n"));
  estado.jogos.push(...dados.jogos);
  atualizarCarrinho();
  const ignorados = Number(dados.ignorados) || 0;
  const avisos = dados.avisos || [];
  log(`Importados ${dados.jogos.length} jogo(s) de ${arquivo.name}` +
    (ignorados ? ` · ${ignorados} repetida(s) ignorada(s)` : ""));
  if (avisos.length && !dados.erros?.length) {
    log(avisos.slice(0, 8).join("\n"));
  }
}

async function simular() {
  if (!estado.jogos.length) {
    alert("O carrinho está vazio.");
    return;
  }
  const res = await fetch("/api/simular", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload()),
  });
  const dados = await res.json();
  if (!res.ok) {
    alert(dados.erro || "Falha na simulação.");
    return;
  }
  mostrarTotais(dados);
  $("log").textContent = [
    `${dados.quantidade} jogo(s) · subtotal ${dados.subtotal}`,
    dados.teimosinha
      ? `Teimosinha +${dados.teimosinha} · total ${dados.total}`
      : `Total ${dados.total}`,
    `${dados.cotas} cota(s) · ${dados.por_cota} por pessoa`,
    `Chance de pelo menos um prêmio: ${dados.chance_premio}`,
    `Chance de ${dados.acertos_maximo} acertos: ${dados.chance_max}`,
    "",
    ...dados.linhas,
  ].join("\n");
}

async function baixarPlanilha() {
  if (!estado.jogos.length) {
    alert("O carrinho está vazio.");
    return;
  }
  const res = await fetch("/api/csv", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload()),
  });
  if (!res.ok) {
    const dados = await res.json();
    alert(dados.erro || "Não gerei a planilha.");
    return;
  }
  const blob = await res.blob();
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `apostas_${estado.modalidade.chave}_${estado.jogos.length}jogos.csv`;
  a.click();
  URL.revokeObjectURL(a.href);
  log("Planilha baixada.");
}

async function enviar() {
  if (!estado.jogos.length) {
    alert("O carrinho está vazio.");
    return;
  }
  if (!confirm(`Enviar ${estado.jogos.length} jogo(s) ao site da Caixa?\nO pagamento continua no site oficial.`)) {
    return;
  }
  const res = await fetch("/api/enviar", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload()),
  });
  const dados = await res.json();
  if (!res.ok) {
    alert(dados.erro || "Não comecei o envio.");
    return;
  }
  log("Enviando ao site… o navegador da Caixa vai abrir.");
  acompanhar(dados.job_id);
}

async function acompanhar(jobId) {
  const res = await fetch(`/api/jobs/${jobId}`);
  const job = await res.json();
  if (job.logs?.length) $("log").textContent = job.logs.join("\n");
  if (!job.done) {
    setTimeout(() => acompanhar(jobId), 1000);
    return;
  }
  if (job.erro) alert(job.erro);
  else alert(`Incluídos: ${job.ok}  ·  Falhas: ${job.falhas}\nConfira o carrinho no navegador antes de pagar.`);
}

function limiteSorteio() {
  return estado.modalidade.sorteados || estado.modalidade.min_dezenas;
}

function desenharExtrasSorteio() {
  const box = $("extras-sorteio");
  box.innerHTML = "";
  const extra = estado.modalidade.extra;
  if (extra === "mes") {
    box.innerHTML = `<label class="rotulo" for="mes-sorteio">Mês sorteado
      <span class="tip" tabindex="0" data-tip="Preenchido pela Caixa quando existir. Se não houver resultado, escolha o mês do sorteio.">?</span></label>
      <select id="mes-sorteio">${MESES.map((n, i) => `<option value="${i + 1}">${n}</option>`).join("")}</select>`;
  } else if (extra === "time") {
    box.innerHTML = `<label class="rotulo" for="time-sorteio">Time sorteado (1 a 80)
      <span class="tip" tabindex="0" data-tip="A API da Caixa manda o nome do time. Se você souber o código da tabela (1 a 80), preencha para conferir o Time do Coração.">?</span></label>
      <input id="time-sorteio" type="number" min="1" max="80">
      <p id="time-sorteio-nome" class="ajuda"></p>`;
  } else if (extra === "trevos") {
    box.innerHTML = `<p class="rotulo">Trevos sorteados</p><div id="trevos-sorteio" class="bolas"></div>`;
    const t = $("trevos-sorteio");
    for (let n = 1; n <= 6; n += 1) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "bola";
      b.textContent = String(n);
      b.addEventListener("click", () => {
        if (estado.trevosSorteio.has(n)) estado.trevosSorteio.delete(n);
        else if (estado.trevosSorteio.size < 2) estado.trevosSorteio.add(n);
        pintarTrevosSorteio();
      });
      t.appendChild(b);
    }
    pintarTrevosSorteio();
  }
}

function pintarTrevosSorteio() {
  $("trevos-sorteio")?.querySelectorAll(".bola").forEach((b, i) => {
    const n = i + 1;
    const on = estado.trevosSorteio.has(n);
    b.classList.toggle("sorteada", on);
    b.style.background = on ? "" : "";
  });
}

function desenharSorteio() {
  const m = estado.modalidade;
  const segundo = m.chave === "dupla-sena";
  $("bloco-sorteio-2").hidden = !segundo;
  _montarGradeSorteio($("bolas-sorteio"), estado.sorteio, atualizarStatusSorteio);
  if (segundo) {
    _montarGradeSorteio($("bolas-sorteio-2"), estado.sorteio2, atualizarStatusSorteio);
  }
  atualizarStatusSorteio();
}

function _montarGradeSorteio(box, conjunto, aoMudar) {
  box.innerHTML = "";
  const m = estado.modalidade;
  if (m.extra === "loteca") {
    box.innerHTML = `<p class="ajuda">Loteca não tem volante de dezenas. A conferência automática fica só para concursos com bolinhas.</p>`;
    return;
  }
  if (m.extra === "colunas") {
    const linha = document.createElement("div");
    linha.className = "linha";
    for (let i = 0; i < 7; i += 1) {
      const inp = document.createElement("input");
      inp.type = "number";
      inp.min = "0";
      inp.max = "9";
      inp.value = [...conjunto][i] ?? "";
      inp.dataset.col = String(i);
      inp.addEventListener("input", () => {
        const vals = [...box.querySelectorAll("input")].map((el) => Number(el.value));
        conjunto.clear();
        vals.forEach((n, idx) => {
          if (!Number.isNaN(n) && elRange(n, 0, 9)) conjunto.add(100 + idx * 10 + n);
        });
        aoMudar();
      });
      linha.appendChild(inp);
    }
    box.appendChild(linha);
    return;
  }
  for (let n = m.dezena_min; n <= m.dezena_max; n += 1) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "bola";
    b.textContent = pad(n, m.largura_digitos);
    b.addEventListener("click", () => {
      if (conjunto.has(n)) conjunto.delete(n);
      else if (conjunto.size >= limiteSorteio()) {
        alert(`O sorteio tem ${limiteSorteio()} dezenas.`);
        return;
      } else conjunto.add(n);
      pintarSorteio(box, conjunto);
      aoMudar();
    });
    box.appendChild(b);
  }
  pintarSorteio(box, conjunto);
}

function elRange(n, a, b) {
  return n >= a && n <= b;
}

function pintarSorteio(box, conjunto) {
  const m = estado.modalidade;
  if (m.extra === "colunas" || m.extra === "loteca") return;
  box.querySelectorAll(".bola").forEach((b, i) => {
    const n = m.dezena_min + i;
    b.classList.toggle("sorteada", conjunto.has(n));
  });
}

function atualizarStatusSorteio() {
  const m = estado.modalidade;
  const alvo = limiteSorteio();
  const nums = [...estado.sorteio].sort((a, b) => a - b).map((n) => pad(n, m.largura_digitos));
  $("status-sorteio").textContent = estado.sorteio.size
    ? `Resultado: ${nums.join("  ")}  (${estado.sorteio.size}/${alvo})`
    : `Marque as ${alvo} dezenas sorteadas, ou busque o concurso na Caixa.`;
}

function dezenasSorteioLista(conjunto) {
  const m = estado.modalidade;
  if (m.extra === "colunas") {
    const box = $("bolas-sorteio");
    return [...box.querySelectorAll("input")].map((el) => Number(el.value)).filter((n) => !Number.isNaN(n));
  }
  return [...conjunto].sort((a, b) => a - b);
}

function aplicarResultado(dados) {
  estado.sorteio = new Set(dados.dezenas || []);
  estado.sorteio2 = new Set(dados.dezenas2 || []);
  estado.trevosSorteio = new Set(dados.trevos || []);
  estado.rateio = dados.rateio || [];
  estado.timeNome = dados.time_nome || "";
  desenharSorteio();
  pintarTrevosSorteio();
  if (estado.modalidade.extra === "colunas") {
    $("bolas-sorteio").querySelectorAll("input").forEach((el, i) => {
      el.value = dados.dezenas?.[i] ?? "";
    });
  }
  if (dados.mes && $("mes-sorteio")) $("mes-sorteio").value = String(dados.mes);
  if ($("time-sorteio-nome")) {
    $("time-sorteio-nome").textContent = dados.time_nome
      ? `Time publicado: ${dados.time_nome}`
      : "";
  }
}

async function buscarResultado() {
  const bruto = $("num-concurso").value.trim();
  const numero = bruto ? Number(bruto) : null;
  $("status-resultado").textContent = numero
    ? `Consultando o concurso ${numero}…`
    : "Consultando o último concurso da modalidade…";
  const res = await fetch("/api/resultado", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ modalidade: estado.modalidade.chave, concurso: numero }),
  });
  const dados = await res.json();
  if (!res.ok) {
    $("status-resultado").textContent = dados.erro || "Não consultei o concurso.";
    return;
  }
  if (!dados.encontrado) {
    estado.rateio = [];
    $("status-resultado").textContent = dados.aviso || "Sem resultado. Marque o volante amarelo.";
    desenharSorteio();
    return;
  }
  aplicarResultado(dados);
  guardarResultadoCache(estado.modalidade.chave, dados);
  if (dados.numero) $("num-concurso").value = String(dados.numero);
  const nums = (dados.dezenas || []).map((n) => pad(n, estado.modalidade.largura_digitos)).join("  ");
  $("status-resultado").textContent =
    `Concurso ${dados.numero}${dados.data ? ` · ${dados.data}` : ""} · ${nums}` +
    (dados.rateio?.length ? ` · ${dados.rateio.length} faixas no rateio` : "");
  log(`Resultado ${dados.numero}: ${nums}`);
}

async function conferirJogos() {
  if (!estado.jogos.length) {
    alert("O carrinho está vazio. Importe ou monte os jogos primeiro.");
    return;
  }
  const dezenas = dezenasSorteioLista(estado.sorteio);
  const corpo = {
    ...payload(),
    dezenas,
    dezenas2: estado.modalidade.chave === "dupla-sena" ? dezenasSorteioLista(estado.sorteio2) : [],
    rateio: estado.rateio,
    trevos: [...estado.trevosSorteio].sort((a, b) => a - b),
    time_nome: estado.timeNome,
    premio_atual: $("hist-premio")?.value.trim() || null,
    concurso: Number($("num-concurso")?.value) || Number($("hist-ultimo")?.value) || null,
    medias: estado.estimativa?.medias || null,
  };
  if ($("mes-sorteio")) corpo.mes = Number($("mes-sorteio").value);
  if ($("time-sorteio") && $("time-sorteio").value) corpo.time = Number($("time-sorteio").value);
  const res = await fetch("/api/conferir", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(corpo),
  });
  const dados = await res.json();
  if (!res.ok) {
    alert(dados.erro || "Não conferi os jogos.");
    return;
  }
  mostrarConferencia(dados);
}

function reais(valor) {
  return Number(valor || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

function chaveDezenas(dezenas) {
  return (dezenas || []).map(Number).sort((a, b) => a - b).join("-");
}

function chaveJogo(item) {
  const dez = chaveDezenas(item?.dezenas);
  const extras = item?.extras || {};
  const trevos = (extras.trevos || []).map(Number).sort((a, b) => a - b).join(".");
  const bits = [
    extras.mes != null && extras.mes !== "" ? `m${extras.mes}` : "",
    extras.time != null && extras.time !== "" ? `t${extras.time}` : "",
    trevos ? `v${trevos}` : "",
  ].filter(Boolean);
  return bits.length ? `${dez}#${bits.join("|")}` : dez;
}

function mesmaFaixa(a, b) {
  return String(a || "").trim().toLowerCase().replace(/\s+/g, " ")
    === String(b || "").trim().toLowerCase().replace(/\s+/g, " ");
}

function htmlRegras(regras) {
  if (!regras) return "";
  const lista = (regras.regras || []).map((r) => `<li>${r}</li>`).join("");
  const passos = (regras.passos || []).map((p) => `
    <tr>
      <td>${p.descricao || ""}</td>
      <td>${p.regra || ""}</td>
      <td class="dir">${p.ganhadores_formatado || "—"}</td>
      <td class="dir">${p.fatia_formatada || "—"}</td>
      <td class="dir">${p.premio_formatado || "—"}</td>
    </tr>`).join("");
  const titulo = regras.concurso_especial
    ? `${regras.nome} · concurso ${regras.concurso} (especial)`
    : regras.final_0
    ? `${regras.nome} · concurso ${regras.concurso} (final 0)`
    : `${regras.nome}${regras.concurso ? ` · concurso ${regras.concurso}` : ""}`;
  const reverso = regras.arrecadacao_formatada
    ? `<p class="ajuda">Prêmio informado (1ª faixa): <strong>${regras.premio_informado_formatado || regras.premio_atual_formatado}</strong>
       · prêmio bruto ${regras.premio_bruto_formatado}
       · arrecadação estimada <strong>${regras.arrecadacao_formatada}</strong>
       (${regras.pct_arrecadacao_formatada} da arrecadação vai ao prêmio bruto).</p>`
    : "";
  return `
    <h3>Regras de premiação — ${titulo}</h3>
    <ul class="regras-lista">${lista}</ul>
    ${reverso}
    ${regras.observacao ? `<p class="ajuda">${regras.observacao}</p>` : ""}
    ${passos ? `
      <table>
        <thead>
          <tr>
            <th>Faixa / etapa</th>
            <th>Regra</th>
            <th class="dir">Ganhadores (piso)</th>
            <th class="dir">Bolão da faixa</th>
            <th class="dir">Prêmio por ganhador</th>
          </tr>
        </thead>
        <tbody>${passos}</tbody>
      </table>` : ""}`;
}

function faixasContempladas(premios) {
  return (premios || []).filter((p) => p.quantidade);
}

function cotasAtuais() {
  return Math.max(1, Number($("cotas").value) || 1);
}

function ajustarMediaCotas(media) {
  const n = cotasAtuais();
  const copia = { ...media };
  if (copia.premio_medio == null) return copia;
  if (n <= 1) return copia;
  const premio = Number(copia.premio_medio) / n;
  const entrar = Number(copia.premio_se_entrar != null ? copia.premio_se_entrar : copia.premio_medio) / n;
  copia.premio_medio = premio;
  copia.premio_se_entrar = entrar;
  copia.premio_medio_formatado = reais(premio);
  copia.premio_se_entrar_formatado = reais(entrar);
  return copia;
}

function mediasProjecao() {
  if (estado.conferencia?.medias_projecao?.length) {
    return estado.conferencia.medias_projecao.map(ajustarMediaCotas);
  }
  if (estado.estimativa?.medias?.length) {
    return estado.estimativa.medias.map(ajustarMediaCotas);
  }
  const rateio = estado.rateio || [];
  if (!rateio.length) return [];
  const cotas = cotasAtuais();
  return rateio.map((f) => {
    const premioMedio = (Number(f.valor) || 0) / cotas;
    return {
      descricao: f.descricao,
      premio_medio: premioMedio,
      premio_medio_formatado: reais(premioMedio),
    };
  });
}

function projetarPremios(premios) {
  const medias = mediasProjecao();
  const faixas = faixasContempladas(premios);
  if (!faixas.length) return null;
  if (!medias.length) {
    const total = faixas.reduce((s, p) => s + (Number(p.total) || 0), 0);
    return {
      total,
      total_formatado: faixas[0] && total ? reais(total) : (faixas.map((p) => p.total_formatado).filter(Boolean)[0] || "—"),
      linhas: faixas.map((p) => ({
        descricao: p.descricao,
        quantidade: p.quantidade,
        quantidade_formatada: String(p.quantidade),
        projetado_formatado: p.total_formatado,
        premio_unitario: p.valor_unitario_formatado,
      })),
    };
  }
  let total = 0;
  const linhas = [];
  for (const p of faixas) {
    const m = medias.find((x) => mesmaFaixa(x.descricao, p.descricao));
    const unit = m ? Number(m.premio_medio) : Number(p.valor_unitario) || 0;
    const valor = p.quantidade * unit;
    total += valor;
    linhas.push({
      descricao: p.descricao,
      quantidade: p.quantidade,
      quantidade_formatada: String(p.quantidade),
      premio_medio_formatado: m?.premio_medio_formatado || p.valor_unitario_formatado,
      premio_unitario: m?.premio_medio_formatado || p.valor_unitario_formatado,
      projetado_formatado: reais(valor),
    });
  }
  return { total, total_formatado: reais(total), linhas };
}

function mapaEstimativas() {
  const mapa = new Map();
  for (const est of estado.estimativa?.estimativas || []) {
    mapa.set(chaveJogo(est), est);
  }
  return mapa;
}

function linhasTabelaJogos() {
  const mapa = mapaEstimativas();
  if (estado.conferencia) {
    return (estado.conferencia.jogos || [])
      .filter((j) => j.contemplado !== false && faixasContempladas(j.premios).length)
      .map((j) => {
        const est = mapa.get(chaveJogo(j));
        const proj = projetarPremios(j.premios);
        const valorNum = proj?.total ?? (Number(j.total) || 0);
        return {
          chave: `conf-${j.indice}-${chaveJogo(j)}`,
          indice: j.indice,
          texto: j.texto,
          acertos: j.acertos,
          acertos2: j.acertos2,
          faixas: faixasContempladas(j.premios).map((p) => p.descricao).join(", "),
          valorNum,
          valor: proj?.total_formatado || j.total_formatado,
          detalhe: {
            ...(est || {}),
            conferencia: proj,
            realizado: est?.realizado || { linhas: proj?.linhas || [] },
            projetado_formatado: proj?.total_formatado || est?.projetado_formatado,
          },
        };
      });
  }
  return (estado.estimativa?.estimativas || [])
    .filter((est) => est.contemplado_ultimo && est.realizado?.linhas?.length)
    .map((est, i) => {
      const proj = projetarPremios(est.realizado.linhas);
      return {
        chave: `est-${i}-${chaveJogo(est)}`,
        indice: i + 1,
        texto: est.texto,
        acertos: est.realizado.linhas.length,
        faixas: est.realizado.linhas.map((l) => l.descricao).join(", "),
        valorNum: proj?.total ?? (Number(est.projetado) || Number(est.realizado.projetado) || 0),
        valor: proj?.total_formatado || est.projetado_formatado || est.realizado.projetado_formatado,
        detalhe: {
          ...est,
          conferencia: proj,
          projetado_formatado: proj?.total_formatado || est.projetado_formatado,
        },
      };
    });
}

function htmlDetalheEstimativa(item) {
  const est = item.detalhe || {};
  const linhasConf = est.conferencia?.linhas || [];
  const linhasHist = est.realizado?.linhas || [];
  const linhas = linhasConf.length ? linhasConf : linhasHist;
  if (!linhas.length) {
    return `<p class="ajuda detalhe-jogo">Sem faixa contemplada para detalhar.</p>`;
  }
  const corpo = linhas.map((l) => `
    <tr>
      <td>${l.descricao}</td>
      <td class="dir">${l.quantidade_formatada || l.quantidade_media_formatada || l.quantidade}</td>
      <td class="dir">${l.premio_medio_formatado || l.premio_unitario || ""}</td>
      <td class="dir">${l.projetado_formatado || l.total_medio_formatado || ""}</td>
    </tr>`).join("");
  const totalProj = est.conferencia?.total_formatado || est.projetado_formatado;
  const hist = (!linhasConf.length && est.realizado?.concursos)
    ? `<p class="ajuda">Este jogo foi contemplado em ${est.realizado.concursos} concurso(s) da série. A projeção é quantidade de prêmios × valor da faixa (11 acertos = R$ 7,00), sem dividir pelos concursos da média.</p>`
    : (linhasConf.length
      ? `<p class="ajuda">Projeção desta conferência: prêmios deste concurso × valor da faixa (11 = R$ 7,00, 12 = R$ 14,00, 13 = R$ 35,00; 14 e 15 pelo restante do prêmio atual).</p>`
      : "");
  const proj = totalProj
    ? `<p class="ganho">Projeção deste jogo ${totalProj}</p>`
    : "";
  return `
    <table class="detalhe-jogo">
      <thead>
        <tr>
          <th>Faixa contemplada</th>
          <th class="dir">Prêmios</th>
          <th class="dir">Prêmio médio da faixa</th>
          <th class="dir">Projeção</th>
        </tr>
      </thead>
      <tbody>${corpo}</tbody>
    </table>
    ${proj}${hist}`;
}

function renderTabelaConferencia() {
  const painel = $("painel-conferencia");
  const linhas = linhasTabelaJogos();
  const temProj = Boolean(mediasProjecao().length || estado.estimativa);
  if (!estado.conferencia && !estado.estimativa) {
    painel.hidden = true;
    painel.innerHTML = "";
    return;
  }
  const resumo = estado.conferencia
    ? (estado.conferencia.resumo_faixas || []).filter((f) => f.quantidade).map((f) => `
      <tr>
        <td>${f.descricao}${f.acumulou ? " (acumulou)" : ""}</td>
        <td class="dir">${f.quantidade}</td>
        <td class="dir">${f.valor_unitario_formatado}</td>
        <td class="dir">${f.total_formatado}</td>
      </tr>`).join("")
    : "";
  const corpoJogos = linhas.length
    ? linhas.map((item) => {
      const aberta = estado.confAberta === item.chave;
      const extra = item.acertos2 != null ? ` · 2º ${item.acertos2}` : "";
      return `
        <tr class="jogo${aberta ? " aberta" : ""}" data-chave="${item.chave}">
          <td>${String(item.indice).padStart(2, "0")}</td>
          <td>${item.texto}</td>
          <td>${item.acertos}${extra}</td>
          <td>${item.faixas}</td>
          <td class="dir">${item.valor}</td>
        </tr>
        ${aberta ? `<tr class="detalhe"><td colspan="5">${htmlDetalheEstimativa(item)}</td></tr>` : ""}`;
    }).join("")
    : `<tr><td colspan="5">Nenhum jogo contemplado.</td></tr>`;
  const avisoRateio = estado.conferencia && !estado.conferencia.tem_rateio
    ? "<p class=\"ajuda\">Sem rateio publicado: os acertos vêm do volante. Informe o prêmio atual para projetar o valor.</p>"
    : "";
  const somaProj = linhas.reduce((s, i) => s + (Number(i.valorNum) || 0), 0);
  const cotas = cotasAtuais();
  const totalConf = Number(estado.conferencia?.total) || 0;
  const totalGanho = temProj
    ? `Projeção ${reais(somaProj)}${cotas > 1 ? " por cota" : ""}`
    : (estado.conferencia
      ? `Total ${estado.conferencia.total_formatado}${cotas > 1 ? ` · ${reais(totalConf / cotas)} por cota` : ""}`
      : "");
  painel.hidden = false;
  painel.innerHTML = `
    ${estado.conferencia ? `
      ${htmlRegras(estado.conferencia.regras)}
      <h3>Rateio e acertos</h3>
      ${avisoRateio}
      <table>
        <thead><tr><th>Faixa</th><th class="dir">Seus prêmios</th><th class="dir">Valor</th><th class="dir">Soma</th></tr></thead>
        <tbody>${resumo || "<tr><td colspan='4'>Nenhuma faixa contemplada.</td></tr>"}</tbody>
      </table>` : ""}
    <h3>Jogos contemplados</h3>
    <p class="ajuda">Só entram jogos que bateram faixa <b>neste concurso</b> (na Lotofácil, 11 acertos ou mais). Quem só pontuou em sorteios antigos da média não aparece.</p>
    <table class="lista-conf">
      <thead>
        <tr>
          <th>#</th>
          <th>Jogo</th>
          <th>Acertos</th>
          <th>Faixas</th>
          <th class="dir">${temProj ? "Projeção" : "Valor"}</th>
        </tr>
      </thead>
      <tbody>${corpoJogos}</tbody>
    </table>
    <p class="ganho">${totalGanho}</p>`;
  painel.querySelectorAll("tr.jogo").forEach((tr) => {
    tr.addEventListener("click", () => {
      const chave = tr.dataset.chave;
      estado.confAberta = estado.confAberta === chave ? null : chave;
      renderTabelaConferencia();
    });
  });
}

function mostrarConferencia(dados) {
  estado.conferencia = dados;
  estado.confAberta = null;
  renderTabelaConferencia();
  $("log").textContent = [
    `Conferência: ${dados.premiados}/${dados.quantidade} jogo(s) · ${dados.total_formatado}`,
    ...(dados.resumo_faixas || []).filter((f) => f.quantidade).map((f) => `${f.descricao}: ${f.quantidade} × ${f.valor_unitario_formatado} = ${f.total_formatado}`),
  ].join("\n");
}

function jogoDoVolante() {
  const m = estado.modalidade;
  if (m.extra === "colunas" || m.extra === "loteca") return null;
  if (estado.selecionados.size < m.min_dezenas) return null;
  const extras = extrasAtuais();
  const dezenas = [...estado.selecionados].sort((a, b) => a - b);
  return {
    identificador: dezenas.map((n) => pad(n, m.largura_digitos)).join(""),
    dezenas,
    extras,
  };
}

function jogosParaEstimar() {
  const atual = jogoDoVolante();
  if (atual) return [atual];
  if (estado.jogos.length) return estado.jogos;
  return [];
}

async function estimarPremio() {
  let jogos;
  try {
    jogos = jogosParaEstimar();
  } catch (err) {
    alert(err.message);
    return;
  }
  if (!jogos.length) {
    alert("Marque as dezenas no volante (à esquerda) ou coloque jogos no carrinho.");
    return;
  }
  const n = Number($("hist-n").value) || 10;
  const ultimoBruto = $("hist-ultimo").value.trim();
  const cache = cacheDaModalidade(estado.modalidade.chave);
  $("status-estimativa").textContent = cache.length
    ? `Buscando os últimos ${n} concursos (${cache.length} já no navegador)…`
    : `Buscando os últimos ${n} concursos… isso pode levar alguns segundos.`;
  $("painel-estimativa").hidden = true;
  const res = await fetch("/api/estimar", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      modalidade: estado.modalidade.chave,
      quantidade: n,
      ultimo: ultimoBruto ? Number(ultimoBruto) : null,
      premio_atual: $("hist-premio").value.trim() || null,
      cotas: Math.max(1, Number($("cotas").value) || 1),
      jogos,
      cache,
    }),
  });
  const dados = await res.json();
  if (!res.ok) {
    $("status-estimativa").textContent = dados.erro || "Não estimei o prêmio.";
    alert(dados.erro || "Não estimei o prêmio.");
    return;
  }
  if (dados.ultimo_sorteado) $("hist-ultimo").value = String(dados.ultimo_sorteado);
  else if (dados.ultimo) $("hist-ultimo").value = String(dados.ultimo);
  for (const item of dados.resultados || []) {
    guardarResultadoCache(estado.modalidade.chave, item);
  }
  mostrarEstimativa(dados);
}

function mostrarEstimativa(dados, resetDetalhe = true) {
  estado.estimativa = dados;
  if (resetDetalhe) estado.confAberta = null;
  const cotas = cotasAtuais();
  const atuais = mediasProjecao();
  const somaProj = linhasTabelaJogos().reduce((s, i) => s + (Number(i.valorNum) || 0), 0);
  const atual = dados.concurso_atual;
  const especial = dados.regras?.nome && dados.regras?.concurso_especial
    ? ` (${dados.regras.nome})`
    : "";
  $("status-estimativa").textContent =
    `Média de ${dados.usados} concurso(s), do ${dados.concursos[dados.concursos.length - 1]} ao ${dados.ultimo_sorteado || dados.ultimo}` +
    (atual ? ` · concurso atual ${atual}${especial}` : "") +
    (dados.premio_atual_formatado ? ` · prêmio informado ${dados.premio_atual_formatado} fatiado` : "") +
    (cotas > 1 ? ` · ${cotas} cotas` : "") +
    (dados.faltando?.length ? ` · ${dados.faltando.length} sem resultado` : "");
  const medias = atuais.map((f) => `
    <tr>
      <td>${f.descricao}</td>
      <td>${f.regra || "—"}</td>
      <td class="dir">${f.ganhadores_formatado}</td>
      <td class="dir">${f.fatia_formatada}</td>
      <td class="dir">${f.premio_medio_formatado}</td>
      <td class="dir">${f.premio_se_entrar_formatado}</td>
    </tr>`).join("");
  const painel = $("painel-estimativa");
  painel.hidden = false;
  const tabelaFaixas = dados.regras?.especializada ? "" : `
    <h3>Ganhadores e fatia ${dados.premio_atual_formatado ? `sobre ${dados.premio_atual_formatado}` : "média"}</h3>
    <table>
      <thead>
        <tr>
          <th>Faixa</th>
          <th>Regra</th>
          <th class="dir">Ganhadores</th>
          <th class="dir">Bolão da faixa</th>
          <th class="dir">Prêmio ${cotas > 1 ? "por cota" : "médio"}</th>
          <th class="dir">Se você entrar${cotas > 1 ? " / cota" : ""}</th>
        </tr>
      </thead>
      <tbody>${medias}</tbody>
    </table>`;
  painel.innerHTML = `
    ${htmlRegras(dados.regras)}
    ${tabelaFaixas}
    <p class="ajuda">${dados.regras?.especializada
      ? "Na Lotofácil o histórico só entra como quantidade de ganhadores (média arredondada para baixo). O valor de cada faixa segue as regras oficiais sobre o prêmio atual."
      : (dados.premio_atual_formatado
        ? `O prêmio informado (${dados.premio_atual_formatado}) é a 1ª faixa; a arrecadação e as demais faixas saem das regras oficiais.`
        : "Sem prêmio informado, uso o valor médio histórico de cada faixa.")}
      ${cotas > 1 ? ` Cada prêmio (incluindo faixas fixas) está dividido por ${cotas} cotas do bolão.` : ""}
      A projeção de cada jogo contemplado fica na tabela de conferência; clique na linha para ver os detalhes.
    </p>`;
  renderTabelaConferencia();
  $("log").textContent = [
    `Estimativa do concurso ${dados.concurso_atual || dados.ultimo} em ${dados.usados} sorteio(s) até ${dados.ultimo_sorteado || dados.ultimo}: ${reais(somaProj)}${cotas > 1 ? " por cota" : ""}`,
    ...atuais.map((f) =>
      `${f.descricao}: ${f.ganhadores_formatado} ganhadores · fatia ${f.fatia_pct_formatada} · prêmio médio ${f.premio_medio_formatado}`),
  ].join("\n");
}

function atualizarProjecaoPorCota() {
  if (estado.estimativa) mostrarEstimativa(estado.estimativa, false);
  else if (estado.conferencia) renderTabelaConferencia();
}

$("dez-volante").addEventListener("input", atualizarStatus);
$("btn-marcar").addEventListener("click", marcarDigitados);
$("btn-surpresa").addEventListener("click", () => surpresinha().catch((e) => alert(e)));
$("btn-limpar").addEventListener("click", limparVolante);
$("btn-cart").addEventListener("click", colocarCarrinho);
$("btn-remover").addEventListener("click", () => {
  if (estado.selecionadoLista == null) {
    alert("Selecione um jogo na lista.");
    return;
  }
  estado.jogos.splice(estado.selecionadoLista, 1);
  estado.selecionadoLista = null;
  atualizarCarrinho();
});
$("btn-esvaziar").addEventListener("click", () => {
  if (estado.jogos.length && confirm("Esvaziar todos os jogos?")) {
    estado.jogos = [];
    estado.selecionadoLista = null;
    atualizarCarrinho();
  }
});
$("btn-lote").addEventListener("click", () => {
  surpresinhaLote(Number($("qtd-lote").value), Number($("dez-lote").value));
});
$("btn-completar").addEventListener("click", () => {
  const alvo = Number($("completar").value);
  if (estado.jogos.length >= alvo) {
    alert(`Já existem ${estado.jogos.length} jogo(s).`);
    return;
  }
  surpresinhaLote(alvo - estado.jogos.length, estado.modalidade.min_dezenas);
});
$("arquivo-csv").addEventListener("change", (ev) => {
  const arquivo = ev.target.files?.[0];
  if (arquivo) importarCsv(arquivo);
  ev.target.value = "";
});
$("cotas").addEventListener("input", () => {
  simularSilencioso();
  atualizarProjecaoPorCota();
});
$("teimosinha").addEventListener("input", () => simularSilencioso());
$("btn-simular").addEventListener("click", () => simular().catch((e) => alert(e)));
$("btn-planilha").addEventListener("click", () => baixarPlanilha().catch((e) => alert(e)));
$("btn-enviar").addEventListener("click", () => enviar().catch((e) => alert(e)));
$("btn-buscar-resultado").addEventListener("click", () => buscarResultado().catch((e) => alert(e)));
$("btn-conferir").addEventListener("click", () => conferirJogos().catch((e) => alert(e)));
$("btn-estimar").addEventListener("click", () => estimarPremio().catch((e) => alert(e)));

const TUTORIAL_PASSOS = [
  {
    titulo: "Escolha o concurso",
    html: `
      <p>As bolinhas coloridas no topo são os concursos da Caixa. Clique em um: Lotofácil, Mega-Sena, Quina…</p>
      <p>A escolhida inverte as cores (fundo colorido, texto branco). As outras ficam com fundo branco e a cor da própria borda.</p>
      <div class="tutorial-exemplo">
        <strong>Exemplo</strong>
        Clique em <b>Lotofácil</b> para marcar 15 números de 01 a 25. Se mudar para Mega-Sena, o carrinho some — os números de um concurso não valem no outro.
      </div>`,
  },
  {
    titulo: "Monte um jogo",
    html: `
      <p>Três jeitos de preencher o volante:</p>
      <ul>
        <li>Clique nas bolinhas até completar a quantidade.</li>
        <li>Digite os números e aperte <b>Marcar</b>.</li>
        <li><b>Surpresinha</b> escolhe ao acaso. Confira e só depois coloque no carrinho.</li>
      </ul>
      <div class="tutorial-exemplo">
        <strong>Exemplo Lotofácil</strong>
        Campo “Dezenas neste jogo” = 15.<br>
        Digite: <code>01 05 07 09 11 12 15 16 18 20 21 22 23 24 25</code> e clique em Marcar.
      </div>
      <p>No Dia de Sorte escolha o mês; na Timemania, o time; na +Milionária, 2 trevos.</p>`,
  },
  {
    titulo: "Coloque no carrinho",
    html: `
      <p>Com o volante completo, clique em <b>Colocar no carrinho</b>. As bolinhas limpam para o próximo jogo. Repita quantas vezes quiser.</p>
      <p>Já tem planilha? Use <b>Importar CSV</b>. O cabeçalho esperado é <code>Jogo, D1, D2, …, Numeros</code> (vírgula ou ponto e vírgula do Excel).</p>
      <div class="tutorial-exemplo">
        <strong>Super Sete e Loteca</strong>
        Não há volante de bolinhas. Importe um CSV ou, se aparecer, use <b>Mais jogos</b>.
      </div>`,
  },
  {
    titulo: "Nome, Teimosinha e cotas",
    html: `
      <ul>
        <li><b>Nome do carrinho</b> — como o favorito aparece no site da Caixa.</li>
        <li><b>Teimosinha</b> — 0 = só este sorteio. 2 = este e os dois seguintes (o preço × 3).</li>
        <li><b>Cotas</b> — só divide o valor na tela. A Caixa cobra o total do grupo.</li>
      </ul>
      <div class="tutorial-exemplo">
        <strong>Exemplo de bolão</strong>
        Dois jogos de Lotofácil (R$ 3,50 cada) = R$ 7,00. Com 2 cotas, cada pessoa fica com <b>R$ 3,50</b>.<br>
        Se Teimosinha = 2, o total vira R$ 21,00 e cada cota R$ 10,50.
      </div>`,
  },
  {
    titulo: "Simule ou baixe a planilha",
    html: `
      <p><b>Simular chances</b> mostra no rodapé o preço e a probabilidade de algum prêmio. Não envia nada à Caixa.</p>
      <p><b>Gerar planilha</b> baixa um CSV para guardar ou reimportar depois.</p>
      <div class="tutorial-exemplo">
        <strong>Opcional: Mais jogos</strong>
        “Gerar e colocar” com 5 jogos de 15 dezenas cria 5 Surpresinhas de uma vez. “Completar até 10” enche o carrinho até essa quantidade.
      </div>`,
  },
  {
    titulo: "Envie ao site da Caixa",
    html: `
      <p><b>Enviar ao site da Caixa</b> abre o Loterias Online e marca os jogos no carrinho oficial.</p>
      <ul>
        <li>Faça login no site da Caixa no seu Chrome, Edge ou Firefox antes.</li>
        <li>O pagamento (Pix, cartão) é só no site oficial. Este programa não cobra.</li>
        <li>Confira o carrinho no navegador que abrir antes de pagar.</li>
      </ul>
      <div class="tutorial-exemplo">
        <strong>Se algo falhar</strong>
        A caixa preta no rodapé mostra o andamento. Você pode gerar a planilha e tentar de novo.
      </div>`,
  },
  {
    titulo: "Conferir um concurso sorteado",
    html: `
      <p>Na faixa <b>Conferir resultado</b>, digite o número do concurso (ex.: 3230) e clique em <b>Buscar resultado</b>.</p>
      <p>O programa lê as dezenas e o rateio em <code>servicebus3.caixa.gov.br</code>. Depois, <b>Conferir jogos</b> cruza com o carrinho e soma os prêmios de cada faixa.</p>
      <div class="tutorial-exemplo">
        <strong>Se a Caixa ainda não publicou</strong>
        O volante amarelo fica livre. Marque o resultado na mão para ver os acertos. Sem rateio, a soma em reais só aparece depois que o concurso for publicado.
      </div>
      <p>Em <b>Estimativa pela média</b>, informe quantos concursos usar. Sem o número do último, o programa lê o <code>numero</code> em <code>/api/lotofacil</code> (ou da modalidade escolhida) e estima o prêmio médio do volante.</p>`,
  },
  {
    titulo: "Como encerrar",
    html: `
      <p><b>Feche esta aba</b> para desligar o aplicativo. Trocar de aba ou atualizar a página (F5) não fecha.</p>
      <p>Passe o mouse (ou toque no <b>?</b>) em qualquer campo para ver a dica daquela função. Este tutorial reabre no botão amarelo <b>Como usar</b>.</p>
      <div class="tutorial-exemplo">
        <strong>Resumo</strong>
        Concurso → volante ou CSV → carrinho → cotas/Teimosinha → simular → enviar → pagar no site da Caixa.
      </div>`,
  },
];

let tutorialIndice = 0;

function posicionarDica(el) {
  const bolha = $("dica-bolha");
  const r = el.getBoundingClientRect();
  const b = bolha.getBoundingClientRect();
  let top = r.top - b.height - 10;
  if (top < 8) top = r.bottom + 10;
  let left = r.left + r.width / 2 - b.width / 2;
  left = Math.max(8, Math.min(left, window.innerWidth - b.width - 8));
  bolha.style.top = `${top}px`;
  bolha.style.left = `${left}px`;
}

function mostrarDica(el) {
  const texto = el.getAttribute("data-tip");
  if (!texto || !$("tutorial").hidden) return;
  const bolha = $("dica-bolha");
  bolha.textContent = texto;
  bolha.hidden = false;
  posicionarDica(el);
}

function esconderDica() {
  $("dica-bolha").hidden = true;
}

function alvoDica(ev) {
  return ev.target.closest?.("[data-tip]") || null;
}

document.addEventListener("pointerover", (ev) => {
  const el = alvoDica(ev);
  if (el) mostrarDica(el);
});
document.addEventListener("pointerout", (ev) => {
  const el = alvoDica(ev);
  if (!el) return;
  if (el.contains(ev.relatedTarget)) return;
  esconderDica();
});
document.addEventListener("focusin", (ev) => {
  if (ev.target.classList.contains("tip")) mostrarDica(ev.target);
});
document.addEventListener("focusout", () => esconderDica());
window.addEventListener("scroll", esconderDica, true);

function pintarTutorial() {
  const passo = TUTORIAL_PASSOS[tutorialIndice];
  $("tutorial-indice").textContent = `Passo ${tutorialIndice + 1} de ${TUTORIAL_PASSOS.length}`;
  $("tutorial-titulo").textContent = passo.titulo;
  $("tutorial-corpo").innerHTML = passo.html;
  $("tutorial-voltar").disabled = tutorialIndice === 0;
  $("tutorial-seguir").textContent =
    tutorialIndice === TUTORIAL_PASSOS.length - 1 ? "Concluir" : "Próximo";
}

function abrirTutorial(inicio = 0) {
  tutorialIndice = inicio;
  esconderDica();
  $("tutorial").hidden = false;
  pintarTutorial();
  $("tutorial-seguir").focus();
}

function fecharTutorial() {
  $("tutorial").hidden = true;
  try {
    localStorage.setItem("lottofill-viu-tutorial", "1");
  } catch (_err) {
    /* modo privado */
  }
  $("btn-tutorial").focus();
}

$("btn-tutorial").addEventListener("click", () => abrirTutorial(0));
$("tutorial-pular").addEventListener("click", fecharTutorial);
$("tutorial-voltar").addEventListener("click", () => {
  if (tutorialIndice > 0) {
    tutorialIndice -= 1;
    pintarTutorial();
  }
});
$("tutorial-seguir").addEventListener("click", () => {
  if (tutorialIndice >= TUTORIAL_PASSOS.length - 1) {
    fecharTutorial();
    return;
  }
  tutorialIndice += 1;
  pintarTutorial();
});
$("tutorial").addEventListener("click", (ev) => {
  if (ev.target.id === "tutorial") fecharTutorial();
});
document.addEventListener("keydown", (ev) => {
  if (ev.key === "Escape" && !$("tutorial").hidden) fecharTutorial();
});

function manterAberto() {
  fetch("/api/vivo", { method: "POST", keepalive: true }).catch(() => {});
}

manterAberto();
setInterval(manterAberto, 2500);
window.addEventListener("pageshow", manterAberto);
window.addEventListener("pagehide", () => {
  navigator.sendBeacon("/api/sair");
});

carregar().then(() => {
  try {
    if (!localStorage.getItem("lottofill-viu-tutorial")) abrirTutorial(0);
  } catch (_err) {
    /* modo privado */
  }
}).catch((err) => {
  log(`Erro ao carregar: ${err}`);
});
