import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { api } from "../api/client.js";
import { cacheDaModalidade, guardarResultadoCache } from "../lib/cache.js";
import { chaveJogo, pad, reais, slugArquivo, textoJogo } from "../lib/format.js";
import { mediasProjecao, projetarPremios } from "../lib/projecao.js";
import { faixasContempladas } from "../lib/format.js";

function limiteSorteio(m) {
  return m?.sorteados || m?.min_dezenas || 0;
}

function payloadDoSalvo(item) {
  return {
    id: item.id,
    modalidade: item.modalidade,
    teimosinha: Number(item.teimosinha) || 0,
    cotas: Math.max(1, Number(item.cotas) || 1),
    nome: item.nome || "",
    salvar_favorito: true,
    jogos: item.jogos || [],
  };
}

function baixarBlob(blob, nome) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = nome;
  a.click();
  URL.revokeObjectURL(a.href);
}

function extrasDe(modalidade, mes, time, trevos) {
  const extra = modalidade?.extra;
  if (extra === "mes") return { mes: Number(mes) };
  if (extra === "time") return { time: Number(time) };
  if (extra === "trevos") {
    if (trevos.length !== 2) throw new Error("Escolha 2 trevos para a +Milionária.");
    return { trevos: [...trevos].sort((a, b) => a - b) };
  }
  return {};
}

export function useLottoFill() {
  const [modalidades, setModalidades] = useState([]);
  const [modalidade, setModalidade] = useState(null);
  const [selecionados, setSelecionados] = useState([]);
  const [trevos, setTrevos] = useState([]);
  const [mes, setMes] = useState(1);
  const [time, setTime] = useState(1);
  const [digitados, setDigitados] = useState("");
  const [dezVolante, setDezVolante] = useState(15);
  const [dezLote, setDezLote] = useState(15);
  const [qtdLote, setQtdLote] = useState(5);
  const [tetoSurpresinha, setTetoSurpresinha] = useState(35);
  const [qtdCompletar, setQtdCompletar] = useState(10);
  const [jogos, setJogos] = useState([]);
  const [selecionadoLista, setSelecionadoLista] = useState(null);
  const [nomeCarrinho, setNomeCarrinho] = useState("Meu carrinho");
  const [salvarFav, setSalvarFav] = useState(true);
  const [salvoLocal, setSalvoLocal] = useState(false);
  const [teimosinha, setTeimosinha] = useState(0);
  const [cotas, setCotas] = useState(1);
  const [totais, setTotais] = useState({ total: "R$ 0,00", porCota: "1 cota(s) · R$ 0,00 por pessoa", cotas: 1 });
  const [logTexto, setLogTexto] = useState("");
  const [passo, setPasso] = useState("Escolha o concurso, marque as dezenas e coloque no carrinho.");
  const [numConcurso, setNumConcurso] = useState("");
  const [statusResultado, setStatusResultado] = useState("Digite o concurso e clique em Buscar resultado.");
  const [sorteio, setSorteio] = useState([]);
  const [sorteio2, setSorteio2] = useState([]);
  const [colunasSorteio, setColunasSorteio] = useState(["", "", "", "", "", "", ""]);
  const [trevosSorteio, setTrevosSorteio] = useState([]);
  const [mesSorteio, setMesSorteio] = useState(1);
  const [timeSorteio, setTimeSorteio] = useState("");
  const [timeNome, setTimeNome] = useState("");
  const [rateio, setRateio] = useState([]);
  const [conferencia, setConferencia] = useState(null);
  const [estimativa, setEstimativa] = useState(null);
  const [confAberta, setConfAberta] = useState(null);
  const [histN, setHistN] = useState(10);
  const [histUltimo, setHistUltimo] = useState("");
  const [histPremio, setHistPremio] = useState("");
  const [statusEstimativa, setStatusEstimativa] = useState("");
  const [tutorialAberto, setTutorialAberto] = useState(false);
  const [tutorialIndice, setTutorialIndice] = useState(0);
  const [erroCarga, setErroCarga] = useState("");
  const [carrinhosSalvos, setCarrinhosSalvos] = useState([]);
  const [erroCarrinhos, setErroCarrinhos] = useState("");
  const [favoritosSalvos, setFavoritosSalvos] = useState([]);
  const [erroFavoritos, setErroFavoritos] = useState("");
  const [carrinhoIdLocal, setCarrinhoIdLocal] = useState(null);
  const [concursoAtual, setConcursoAtual] = useState(null);

  const jogosRef = useRef(jogos);
  jogosRef.current = jogos;
  const modalidadeRef = useRef(modalidade);
  modalidadeRef.current = modalidade;
  const carrinhoIdRef = useRef(carrinhoIdLocal);
  carrinhoIdRef.current = carrinhoIdLocal;
  const logRef = useRef("");

  const log = useCallback((msg) => {
    logRef.current = logRef.current ? `${logRef.current}\n${msg}` : msg;
    setLogTexto(logRef.current);
  }, []);

  const substituirLog = useCallback((msg) => {
    logRef.current = msg;
    setLogTexto(msg);
  }, []);

  const cotasAtuais = useCallback(() => Math.max(1, Number(cotas) || 1), [cotas]);

  const payload = useCallback(() => ({
    id: carrinhoIdRef.current || undefined,
    modalidade: modalidadeRef.current?.chave,
    teimosinha: Number(teimosinha) || 0,
    cotas: cotasAtuais(),
    nome: nomeCarrinho,
    salvar_favorito: salvarFav,
    jogos: jogosRef.current,
  }), [teimosinha, cotasAtuais, nomeCarrinho, salvarFav]);

  const aplicarConcurso = useCallback((dados) => {
    if (!dados) return;
    setConcursoAtual((prev) => ({
      ...(prev || {}),
      ultimo_sorteado: dados.ultimo_sorteado ?? prev?.ultimo_sorteado ?? null,
      concurso: dados.concurso ?? prev?.concurso ?? null,
      concurso_enviado: dados.concurso_enviado ?? prev?.concurso_enviado ?? null,
    }));
  }, []);

  const carregarConcursoAtual = useCallback(async (chave) => {
    if (!chave) return null;
    try {
      const dados = await api.concursoAtual(chave);
      aplicarConcurso(dados);
      return dados;
    } catch {
      return null;
    }
  }, [aplicarConcurso]);

  const carregarCarrinhosSalvos = useCallback(async () => {
    try {
      const lista = await api.carrinhos();
      setCarrinhosSalvos(Array.isArray(lista) ? lista : []);
      setErroCarrinhos("");
    } catch (err) {
      setErroCarrinhos(err.message || "Não li os carrinhos salvos.");
    }
  }, []);

  const carregarFavoritos = useCallback(async () => {
    try {
      const lista = await api.favoritos();
      setFavoritosSalvos(Array.isArray(lista) ? lista : []);
      setErroFavoritos("");
    } catch (err) {
      setErroFavoritos(err.message || "Não li as apostas favoritas.");
    }
  }, []);

  const persistirCarrinho = useCallback(async (origem = "manual", lista, nome) => {
    const atuais = lista ?? jogosRef.current;
    if (!atuais.length || !modalidadeRef.current) return null;
    const corpo = {
      ...payload(),
      jogos: atuais,
      origem,
      nome: nome || payload().nome,
    };
    const tentar = async (id) => api.salvarCarrinho({
      ...corpo,
      id: id || undefined,
    });
    try {
      let salvo;
      try {
        salvo = await tentar(carrinhoIdRef.current);
      } catch (err) {
        if (err.status === 404 && carrinhoIdRef.current) {
          carrinhoIdRef.current = null;
          setCarrinhoIdLocal(null);
          salvo = await tentar(null);
        } else {
          throw err;
        }
      }
      carrinhoIdRef.current = salvo.id;
      setCarrinhoIdLocal(salvo.id);
      setCarrinhosSalvos((prev) => [salvo, ...prev.filter((c) => c.id !== salvo.id)]);
      setSalvoLocal(true);
      aplicarConcurso(salvo);
      return salvo;
    } catch (err) {
      log(`Não gravei o carrinho: ${err.message || err}`);
      return null;
    }
  }, [aplicarConcurso, log, payload]);

  const mostrarTotais = useCallback((dados) => {
    const n = dados.cotas || 1;
    setTotais({
      total: dados.total,
      cotas: n,
      porCota: n === 1
        ? `1 cota · ${dados.por_cota} (só você)`
        : `${n} cotas · ${dados.por_cota} por pessoa`,
    });
  }, []);

  const simularSilencioso = useCallback(async (lista) => {
    const atuais = lista ?? jogosRef.current;
    const nCotas = Math.max(1, Number(cotas) || 1);
    if (!atuais.length) {
      setTotais({
        total: "R$ 0,00",
        cotas: nCotas,
        porCota: `${nCotas} cota(s) · R$ 0,00 por pessoa`,
      });
      return;
    }
    try {
      const dados = await api.simular({
        ...payload(),
        jogos: atuais,
        cotas: nCotas,
      });
      mostrarTotais(dados);
    } catch {
      /* silêncio como no original */
    }
  }, [cotas, mostrarTotais, payload]);

  const escolher = useCallback((chave, atuais = modalidades) => {
    const m = atuais.find((x) => x.chave === chave);
    if (!m) return;
    if (jogosRef.current.length && modalidadeRef.current && modalidadeRef.current.chave !== chave) {
      if (!confirm("O carrinho desta modalidade será esvaziado. Continuar?")) return;
      setJogos([]);
      jogosRef.current = [];
      setSalvoLocal(false);
      carrinhoIdRef.current = null;
      setCarrinhoIdLocal(null);
    }
    setModalidade(m);
    setConcursoAtual(null);
    void carregarConcursoAtual(m.chave);
    setSelecionados([]);
    setTrevos([]);
    setMes(1);
    setTime(1);
    setSorteio([]);
    setSorteio2([]);
    setColunasSorteio(["", "", "", "", "", "", ""]);
    setTrevosSorteio([]);
    setRateio([]);
    setTimeNome("");
    setTimeSorteio("");
    setConferencia(null);
    setEstimativa(null);
    setConfAberta(null);
    setStatusResultado("Digite o concurso e clique em Buscar resultado.");
    setStatusEstimativa("");
    setDezVolante(m.min_dezenas);
    setDezLote(m.min_dezenas);
    setNomeCarrinho((atual) => {
      if (!atual || atual === "Meu carrinho" || atuais.some((x) => x.nome === atual)) {
        return m.nome;
      }
      return atual;
    });
    setSelecionadoLista(null);
    setDigitados("");
    setPasso("Marque as dezenas e coloque no carrinho.");
    void simularSilencioso([]);
  }, [carregarConcursoAtual, modalidades, simularSilencioso]);

  useEffect(() => {
    let vivo = true;
    api.modalidades()
      .then((lista) => {
        if (!vivo) return;
        setModalidades(lista);
        const loto = lista.find((m) => m.chave === "lotofacil") || lista[0];
        if (loto) escolher(loto.chave, lista);
        void carregarFavoritos();
        try {
          if (!localStorage.getItem("lottofill-viu-tutorial")) {
            setTutorialAberto(true);
            setTutorialIndice(0);
          }
        } catch {
          /* modo privado */
        }
      })
      .catch((err) => {
        if (!vivo) return;
        setErroCarga(String(err));
        log(`Erro ao carregar: ${err}`);
      });
    return () => { vivo = false; };
    // carrega uma vez; escolher recebe a lista da API
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    const bater = () => { api.vivo(); };
    bater();
    const id = setInterval(bater, 2500);
    const onShow = () => bater();
    const onHide = () => api.sair();
    window.addEventListener("pageshow", onShow);
    window.addEventListener("pagehide", onHide);
    return () => {
      clearInterval(id);
      window.removeEventListener("pageshow", onShow);
      window.removeEventListener("pagehide", onHide);
    };
  }, []);

  useEffect(() => {
    void simularSilencioso(jogos);
  }, [jogos, teimosinha, cotas, simularSilencioso]);

  const toggleDezena = useCallback((n) => {
    const m = modalidadeRef.current;
    if (!m) return;
    setSelecionados((prev) => {
      if (prev.includes(n)) return prev.filter((x) => x !== n);
      if (prev.length >= m.max_dezenas) {
        alert(`${m.nome} aceita no máximo ${m.max_dezenas} dezenas.`);
        return prev;
      }
      return [...prev, n];
    });
  }, []);

  const toggleTrevo = useCallback((n) => {
    setTrevos((prev) => {
      if (prev.includes(n)) return prev.filter((x) => x !== n);
      if (prev.length >= 2) return prev;
      return [...prev, n];
    });
  }, []);

  const toggleTrevoSorteio = useCallback((n) => {
    setTrevosSorteio((prev) => {
      if (prev.includes(n)) return prev.filter((x) => x !== n);
      if (prev.length >= 2) return prev;
      return [...prev, n];
    });
  }, []);

  const toggleSorteio = useCallback((n, segundo = false) => {
    const m = modalidadeRef.current;
    const max = limiteSorteio(m);
    const setter = segundo ? setSorteio2 : setSorteio;
    setter((prev) => {
      if (prev.includes(n)) return prev.filter((x) => x !== n);
      if (prev.length >= max) {
        alert(`O sorteio tem ${max} dezenas.`);
        return prev;
      }
      return [...prev, n];
    });
  }, []);

  const limparVolante = useCallback(() => {
    setSelecionados([]);
    setDigitados("");
  }, []);

  const marcarDigitados = useCallback(() => {
    const m = modalidadeRef.current;
    const partes = digitados.replace(/[,;]/g, " ").trim().split(/\s+/).filter(Boolean);
    const nums = partes.map((p) => Number(p));
    if (nums.some((n) => Number.isNaN(n))) {
      alert("Use só números, separados por espaço. Ex.: 01 05 12");
      return;
    }
    const escolhidos = [];
    for (const n of nums) {
      if (n >= m.dezena_min && n <= m.dezena_max && escolhidos.length < m.max_dezenas && !escolhidos.includes(n)) {
        escolhidos.push(n);
      }
    }
    setSelecionados(escolhidos);
  }, [digitados]);

  const surpresinha = useCallback(async () => {
    const m = modalidadeRef.current;
    if (!m.pode_gerar || m.extra === "colunas" || m.extra === "loteca") {
      alert("Neste concurso use Mais jogos ou importe uma planilha.");
      return;
    }
    try {
      const dados = await api.surpresinha({
        modalidade: m.chave,
        dezenas: Number(dezVolante),
        quantidade: 1,
        existentes: jogosRef.current,
      });
      const jogo = dados.jogos[0];
      setSelecionados(jogo.dezenas);
      if (jogo.extras?.mes) setMes(Number(jogo.extras.mes));
      if (jogo.extras?.time) setTime(Number(jogo.extras.time));
      if (jogo.extras?.trevos) setTrevos(jogo.extras.trevos);
    } catch (err) {
      alert(err.message || "Não consegui gerar o jogo.");
    }
  }, [dezVolante]);

  const colocarCarrinho = useCallback(() => {
    const m = modalidadeRef.current;
    if (m.extra === "colunas" || m.extra === "loteca") {
      alert("Importe uma planilha ou use Mais jogos.");
      return;
    }
    if (selecionados.length < m.min_dezenas) {
      alert(`Marque pelo menos ${m.min_dezenas} dezenas (estão ${selecionados.length}).`);
      return;
    }
    let extras;
    try {
      extras = extrasDe(m, mes, time, trevos);
    } catch (err) {
      alert(err.message);
      return;
    }
    const dezenas = [...selecionados].sort((a, b) => a - b);
    const jogo = {
      identificador: dezenas.map((n) => pad(n, m.largura_digitos)).join(""),
      dezenas,
      extras,
    };
    if (jogosRef.current.some((j) => chaveJogo(j) === chaveJogo(jogo))) {
      log("Aposta repetida, ignorada.");
      return;
    }
    const novos = [...jogosRef.current, jogo];
    setJogos(novos);
    jogosRef.current = novos;
    setSalvoLocal(false);
    limparVolante();
    log(`Jogo adicionado. Total no carrinho: ${novos.length}.`);
    setPasso("Inspecione o carrinho ao lado. Ajuste cotas/Teimosinha e envie, ou monte outro jogo.");
  }, [selecionados, mes, time, trevos, limparVolante, log]);

  const removerSelecionado = useCallback(() => {
    if (selecionadoLista == null) {
      alert("Selecione um jogo na lista.");
      return;
    }
    const restantes = jogosRef.current.filter((_, i) => i !== selecionadoLista);
    setJogos(restantes);
    jogosRef.current = restantes;
    setSelecionadoLista(null);
    setSalvoLocal(false);
  }, [selecionadoLista]);

  const esvaziar = useCallback(() => {
    if (jogosRef.current.length && confirm("Esvaziar todos os jogos?")) {
      setJogos([]);
      jogosRef.current = [];
      setSelecionadoLista(null);
      setSalvoLocal(false);
      carrinhoIdRef.current = null;
      setCarrinhoIdLocal(null);
    }
  }, []);

  const surpresinhaLote = useCallback(async (qtd, dez) => {
    try {
      const dados = await api.surpresinha({
        modalidade: modalidadeRef.current.chave,
        dezenas: dez,
        quantidade: qtd,
        existentes: jogosRef.current,
      });
      setJogos((prev) => {
        const mesclados = [...prev, ...dados.jogos];
        jogosRef.current = mesclados;
        return mesclados;
      });
      setSalvoLocal(false);
      log(`Surpresinha em lote: +${dados.jogos.length} jogo(s).`);
    } catch (err) {
      alert(err.message || "Não consegui gerar os jogos.");
    }
  }, [log]);

  const gerarLote = useCallback(() => {
    void surpresinhaLote(Number(qtdLote), Number(dezLote));
  }, [qtdLote, dezLote, surpresinhaLote]);

  const completarCarrinho = useCallback(async (modoPedido) => {
    const m = modalidadeRef.current;
    if (!m?.pode_gerar || m.extra === "colunas" || m.extra === "loteca") {
      alert("Nesta modalidade as surpresinhas não estão disponíveis. Importe uma planilha.");
      return;
    }
    const teto = Number(tetoSurpresinha);
    if (!(teto > 0)) {
      alert("Informe o teto em reais. O valor do carrinho não pode passar desse teto.");
      return;
    }
    const modo = modoPedido === "quantidade" ? "quantidade" : "valor";
    const quantidade = Number(qtdCompletar);
    if (modo === "quantidade" && !(quantidade >= 1)) {
      alert("Informe quantos jogos o carrinho deve ter.");
      return;
    }
    if (modo === "quantidade" && jogosRef.current.length >= quantidade) {
      alert(`Já existem ${jogosRef.current.length} jogo(s).`);
      return;
    }
    try {
      const dados = await api.completarSurpresinhas({
        modalidade: m.chave,
        jogos: jogosRef.current,
        teto,
        modo,
        quantidade: modo === "quantidade" ? quantidade : undefined,
        teimosinha: Number(teimosinha) || 0,
      });
      const novosJogos = dados.jogos || [];
      if (!novosJogos.length) {
        alert(
          modo === "quantidade"
            ? `O teto de ${dados.teto || teto} não cabe mais um jogo simples.`
            : `O carrinho já está no teto de ${dados.teto || teto}.`,
        );
        return;
      }
      const mesclados = [...jogosRef.current, ...novosJogos];
      setJogos(mesclados);
      jogosRef.current = mesclados;
      setSalvoLocal(false);
      let msg = `Surpresinhas: +${novosJogos.length} jogo(s) simples. Total ${dados.total_jogos} · ${dados.total}.`;
      if (dados.limitado_pelo_teto && modo === "quantidade" && dados.total_jogos < quantidade) {
        msg += ` Parei no teto de ${dados.teto}.`;
      }
      log(msg);
      setPasso("Surpresinhas no carrinho. Confira os jogos e o valor antes de enviar.");
    } catch (err) {
      alert(err.message || "Não consegui completar com surpresinhas.");
    }
  }, [tetoSurpresinha, qtdCompletar, teimosinha, log]);

  const importarCsv = useCallback(async (arquivo) => {
    try {
      const csv = await arquivo.text();
      const dados = await api.parseCsv({
        modalidade: modalidadeRef.current.chave,
        csv,
        nome: arquivo.name,
        existentes: jogosRef.current,
      });
      if (dados.erros?.length) alert(dados.erros.slice(0, 8).join("\n"));
      const mesclados = [...jogosRef.current, ...dados.jogos];
      setJogos(mesclados);
      jogosRef.current = mesclados;
      setSalvoLocal(false);
      const ignorados = Number(dados.ignorados) || 0;
      const avisos = dados.avisos || [];
      log(`Importados ${dados.jogos.length} jogo(s) de ${arquivo.name}` +
        (ignorados ? ` · ${ignorados} repetida(s) ignorada(s)` : ""));
      if (avisos.length && !dados.erros?.length) {
        log(avisos.slice(0, 8).join("\n"));
      }
      if (dados.jogos.length) {
        const atual = String(nomeCarrinho || "").trim();
        const nomeArquivo = arquivo.name.replace(/\.csv$/i, "");
        const nome = (!atual || atual === modalidadeRef.current?.nome)
          ? (nomeArquivo || atual)
          : atual;
        if (nome && nome !== atual) setNomeCarrinho(nome);
        setPasso("Planilha no carrinho. Inspecione os jogos e salve ou envie.");
      }
    } catch (err) {
      alert(err.message || "Não li a planilha.");
    }
  }, [log, nomeCarrinho]);

  const simular = useCallback(async () => {
    if (!jogosRef.current.length) {
      alert("O carrinho está vazio.");
      return;
    }
    try {
      const dados = await api.simular(payload());
      mostrarTotais(dados);
      substituirLog([
        `${dados.quantidade} jogo(s) · subtotal ${dados.subtotal}`,
        dados.teimosinha
          ? `Teimosinha +${dados.teimosinha} · total ${dados.total}`
          : `Total ${dados.total}`,
        `${dados.cotas} cota(s) · ${dados.por_cota} por pessoa`,
        `Chance de pelo menos um prêmio: ${dados.chance_premio}`,
        `Chance de ${dados.acertos_maximo} acertos: ${dados.chance_max}`,
        "",
        ...dados.linhas,
      ].join("\n"));
    } catch (err) {
      alert(err.message || "Falha na simulação.");
    }
  }, [mostrarTotais, payload, substituirLog]);

  const baixarPlanilha = useCallback(async () => {
    if (!jogosRef.current.length) {
      alert("O carrinho está vazio.");
      return;
    }
    try {
      const blob = await api.csv(payload());
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `apostas_${modalidadeRef.current.chave}_${jogosRef.current.length}jogos.csv`;
      a.click();
      URL.revokeObjectURL(a.href);
      log("Planilha baixada.");
    } catch (err) {
      alert(err.message || "Não gerei a planilha.");
    }
  }, [log, payload]);

  const acompanhar = useCallback(async (jobId) => {
    try {
      const job = await api.job(jobId);
      if (job.logs?.length) substituirLog(job.logs.join("\n"));
      if (!job.done) {
        setTimeout(() => acompanhar(jobId), 1000);
        return;
      }
      if (job.erro) alert(job.erro);
      else alert(`Incluídos: ${job.ok}  ·  Falhas: ${job.falhas}\nConfira o carrinho no navegador antes de pagar.`);
    } catch (err) {
      alert(err.message || "Falha ao acompanhar o envio.");
    }
  }, [substituirLog]);

  const enviar = useCallback(async () => {
    if (!jogosRef.current.length) {
      alert("O carrinho está vazio.");
      return;
    }
    if (!confirm(`Enviar ${jogosRef.current.length} jogo(s) ao site da Caixa?\nO pagamento continua no site oficial.`)) {
      return;
    }
    const aba = window.open("about:blank", "_blank");
    try {
      let salvo = null;
      if (salvarFav) {
        salvo = await persistirCarrinho("manual");
        if (!salvo) log("Não gravei o carrinho local; sigo com o envio.");
      }
      const dados = await api.enviar({
        ...payload(),
        id: salvo?.id || carrinhoIdRef.current || undefined,
      });
      if (dados.concurso) {
        aplicarConcurso({
          ...dados,
          concurso_enviado: dados.concurso,
        });
        setPasso("Vou marcar os jogos na sessão da Caixa que já está logada no Chrome.");
        log(`Enviando ao concurso ${dados.concurso} (último sorteio ${dados.ultimo_sorteado})… usando a sessão já aberta no Chrome.`);
      } else {
        setPasso("Vou marcar os jogos na sessão da Caixa que já está logada no Chrome.");
        log("Enviando ao site… usando a sessão já aberta no Chrome.");
      }
      if (dados.carrinho) {
        setCarrinhosSalvos((prev) => [dados.carrinho, ...prev.filter((c) => c.id !== dados.carrinho.id)]);
      }
      if (dados.url && aba) {
        aba.location.href = dados.url;
        log(`Abrindo ${dados.url}`);
      } else if (aba) {
        aba.close();
      }
      void acompanhar(dados.job_id);
    } catch (err) {
      try { aba?.close(); } catch { /* popup bloqueado */ }
      alert(err.message || "Não comecei o envio.");
    }
  }, [acompanhar, aplicarConcurso, log, payload, persistirCarrinho, salvarFav, setPasso]);

  const aplicarResultado = useCallback((dados, m) => {
    setSorteio(dados.dezenas || []);
    setSorteio2(dados.dezenas2 || []);
    setTrevosSorteio(dados.trevos || []);
    setRateio(dados.rateio || []);
    setTimeNome(dados.time_nome || "");
    if (m.extra === "colunas") {
      const vals = ["", "", "", "", "", "", ""];
      (dados.dezenas || []).forEach((n, i) => {
        if (i < 7) vals[i] = n;
      });
      setColunasSorteio(vals);
    }
    if (dados.mes) setMesSorteio(Number(dados.mes));
    if (dados.time) setTimeSorteio(String(dados.time));
  }, []);

  const buscarResultado = useCallback(async () => {
    const bruto = String(numConcurso || "").trim();
    const numero = bruto ? Number(bruto) : null;
    setStatusResultado(numero
      ? `Consultando o concurso ${numero}…`
      : "Consultando o último concurso da modalidade…");
    try {
      const dados = await api.resultado({
        modalidade: modalidadeRef.current.chave,
        concurso: numero,
      });
      if (!dados.encontrado) {
        setRateio([]);
        setStatusResultado(dados.aviso || "Sem resultado. Marque o volante amarelo.");
        return;
      }
      aplicarResultado(dados, modalidadeRef.current);
      guardarResultadoCache(modalidadeRef.current.chave, dados);
      if (dados.numero) setNumConcurso(String(dados.numero));
      const nums = (dados.dezenas || []).map((n) => pad(n, modalidadeRef.current.largura_digitos)).join("  ");
      setStatusResultado(
        `Concurso ${dados.numero}${dados.data ? ` · ${dados.data}` : ""} · ${nums}` +
        (dados.rateio?.length ? ` · ${dados.rateio.length} faixas no rateio` : ""),
      );
      log(`Resultado ${dados.numero}: ${nums}`);
    } catch (err) {
      setStatusResultado(err.message || "Não consultei o concurso.");
    }
  }, [aplicarResultado, log, numConcurso]);

  const dezenasSorteioLista = useCallback((lista, colunas) => {
    const m = modalidadeRef.current;
    if (m.extra === "colunas") {
      return colunas
        .filter((el) => String(el).trim() !== "")
        .map((el) => Number(el))
        .filter((n) => !Number.isNaN(n));
    }
    return [...lista].sort((a, b) => a - b);
  }, []);

  const conferirJogos = useCallback(async () => {
    if (!jogosRef.current.length) {
      alert("O carrinho está vazio. Importe ou monte os jogos primeiro.");
      return;
    }
    const m = modalidadeRef.current;
    const corpo = {
      ...payload(),
      dezenas: dezenasSorteioLista(sorteio, colunasSorteio),
      dezenas2: m.chave === "dupla-sena" ? dezenasSorteioLista(sorteio2, colunasSorteio) : [],
      rateio,
      trevos: [...trevosSorteio].sort((a, b) => a - b),
      time_nome: timeNome,
      premio_atual: String(histPremio || "").trim() || null,
      concurso: Number(numConcurso) || Number(histUltimo) || null,
      medias: estimativa?.medias || null,
    };
    if (m.extra === "mes") corpo.mes = Number(mesSorteio);
    if (m.extra === "time" && timeSorteio) corpo.time = Number(timeSorteio);
    try {
      const dados = await api.conferir(corpo);
      setConferencia(dados);
      setConfAberta(null);
      substituirLog([
        `Conferência: ${dados.premiados}/${dados.quantidade} jogo(s) · ${dados.total_formatado}`,
        ...(dados.resumo_faixas || []).filter((f) => f.quantidade).map(
          (f) => `${f.descricao}: ${f.quantidade} × ${f.valor_unitario_formatado} = ${f.total_formatado}`,
        ),
      ].join("\n"));
    } catch (err) {
      alert(err.message || "Não conferi os jogos.");
    }
  }, [
    colunasSorteio, dezenasSorteioLista, estimativa, histPremio, histUltimo,
    mesSorteio, numConcurso, payload, rateio, sorteio, sorteio2, substituirLog,
    timeNome, timeSorteio, trevosSorteio,
  ]);

  const jogoDoVolante = useCallback(() => {
    const m = modalidadeRef.current;
    if (!m || m.extra === "colunas" || m.extra === "loteca") return null;
    if (selecionados.length < m.min_dezenas) return null;
    const extras = extrasDe(m, mes, time, trevos);
    const dezenas = [...selecionados].sort((a, b) => a - b);
    return {
      identificador: dezenas.map((n) => pad(n, m.largura_digitos)).join(""),
      dezenas,
      extras,
    };
  }, [mes, selecionados, time, trevos]);

  const estimarPremio = useCallback(async () => {
    let paraEstimar;
    try {
      const atual = jogoDoVolante();
      paraEstimar = atual ? [atual] : jogosRef.current;
    } catch (err) {
      alert(err.message);
      return;
    }
    if (!paraEstimar.length) {
      alert("Marque as dezenas no volante (à esquerda) ou coloque jogos no carrinho.");
      return;
    }
    const n = Number(histN) || 10;
    const ultimoBruto = String(histUltimo || "").trim();
    const cache = cacheDaModalidade(modalidadeRef.current.chave);
    setStatusEstimativa(cache.length
      ? `Buscando os últimos ${n} concursos (${cache.length} já no navegador)…`
      : `Buscando os últimos ${n} concursos… isso pode levar alguns segundos.`);
    try {
      const dados = await api.estimar({
        modalidade: modalidadeRef.current.chave,
        quantidade: n,
        ultimo: ultimoBruto ? Number(ultimoBruto) : null,
        premio_atual: String(histPremio || "").trim() || null,
        cotas: cotasAtuais(),
        jogos: paraEstimar,
        cache,
      });
      if (dados.ultimo_sorteado) setHistUltimo(String(dados.ultimo_sorteado));
      else if (dados.ultimo) setHistUltimo(String(dados.ultimo));
      for (const item of dados.resultados || []) {
        guardarResultadoCache(modalidadeRef.current.chave, item);
      }
      setEstimativa(dados);
      setConfAberta(null);
    } catch (err) {
      setStatusEstimativa(err.message || "Não estimei o prêmio.");
      alert(err.message || "Não estimei o prêmio.");
    }
  }, [cotasAtuais, histN, histPremio, histUltimo, jogoDoVolante]);

  const medias = useMemo(
    () => mediasProjecao({ conferencia, estimativa, rateio, cotas: cotasAtuais() }),
    [conferencia, estimativa, rateio, cotasAtuais],
  );

  const linhasTabela = useMemo(() => {
    const mapa = new Map();
    for (const est of estimativa?.estimativas || []) {
      mapa.set(chaveJogo(est), est);
    }
    if (conferencia) {
      return (conferencia.jogos || [])
        .filter((j) => j.contemplado !== false && faixasContempladas(j.premios).length)
        .map((j) => {
          const est = mapa.get(chaveJogo(j));
          const proj = projetarPremios(j.premios, medias);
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
    return (estimativa?.estimativas || [])
      .filter((est) => est.contemplado_ultimo && est.realizado?.linhas?.length)
      .map((est, i) => {
        const proj = projetarPremios(est.realizado.linhas, medias);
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
  }, [conferencia, estimativa, medias]);

  const somaProj = useMemo(
    () => linhasTabela.reduce((s, i) => s + (Number(i.valorNum) || 0), 0),
    [linhasTabela],
  );

  useEffect(() => {
    if (!estimativa) return;
    const n = cotasAtuais();
    const atual = estimativa.concurso_atual;
    const especial = estimativa.regras?.nome && estimativa.regras?.concurso_especial
      ? ` (${estimativa.regras.nome})`
      : "";
    setStatusEstimativa(
      `Média de ${estimativa.usados} concurso(s), do ${estimativa.concursos[estimativa.concursos.length - 1]} ao ${estimativa.ultimo_sorteado || estimativa.ultimo}` +
      (atual ? ` · concurso atual ${atual}${especial}` : "") +
      (estimativa.premio_atual_formatado ? ` · prêmio informado ${estimativa.premio_atual_formatado} fatiado` : "") +
      (n > 1 ? ` · ${n} cotas` : "") +
      (estimativa.faltando?.length ? ` · ${estimativa.faltando.length} sem resultado` : ""),
    );
    substituirLog([
      `Estimativa do concurso ${estimativa.concurso_atual || estimativa.ultimo} em ${estimativa.usados} sorteio(s) até ${estimativa.ultimo_sorteado || estimativa.ultimo}: ${reais(somaProj)}${n > 1 ? " por cota" : ""}`,
      ...medias.map((f) =>
        `${f.descricao}: ${f.ganhadores_formatado} ganhadores · fatia ${f.fatia_pct_formatada} · prêmio médio ${f.premio_medio_formatado}`),
    ].join("\n"));
  }, [cotasAtuais, estimativa, medias, somaProj, substituirLog]);

  const statusVolante = useMemo(() => {
    if (!modalidade) return "";
    const alvo = Number(dezVolante) || modalidade.min_dezenas;
    const marcas = [...selecionados].sort((a, b) => a - b).map((n) => pad(n, modalidade.largura_digitos)).join("  ") || "nenhuma ainda";
    return `Você marcou ${selecionados.length} de ${alvo} (pode de ${modalidade.min_dezenas} a ${modalidade.max_dezenas}):  ${marcas}`;
  }, [dezVolante, modalidade, selecionados]);

  const statusSorteio = useMemo(() => {
    if (!modalidade) return "";
    const alvo = limiteSorteio(modalidade);
    const nums = [...sorteio].sort((a, b) => a - b).map((n) => pad(n, modalidade.largura_digitos));
    return sorteio.length
      ? `Resultado: ${nums.join("  ")}  (${sorteio.length}/${alvo})`
      : `Marque as ${alvo} dezenas sorteadas, ou busque o concurso na Caixa.`;
  }, [modalidade, sorteio]);

  const jogosLista = useMemo(() => {
    const chaveMod = modalidade?.chave;
    const chavesFav = new Set(
      favoritosSalvos
        .filter((f) => !chaveMod || f.modalidade === chaveMod)
        .map((f) => f.chave),
    );
    return jogos.map((jogo, i) => ({
      jogo,
      chave: chaveJogo(jogo),
      texto: textoJogo(jogo, i + 1, modalidade || { largura_digitos: 2 }),
      sel: selecionadoLista === i,
      favorito: chavesFav.has(chaveJogo(jogo)),
    }));
  }, [favoritosSalvos, jogos, modalidade, selecionadoLista]);

  const favoritosDaModalidade = useMemo(
    () => favoritosSalvos.filter((f) => f.modalidade === modalidade?.chave),
    [favoritosSalvos, modalidade],
  );

  const fecharTutorial = useCallback(() => {
    setTutorialAberto(false);
    try {
      localStorage.setItem("lottofill-viu-tutorial", "1");
    } catch {
      /* modo privado */
    }
  }, []);

  const salvarCarrinhoLocal = useCallback(async () => {
    if (!jogosRef.current.length) {
      alert("O carrinho está vazio.");
      return;
    }
    const gravado = await persistirCarrinho("manual");
    if (gravado) {
      log(`Carrinho salvo: ${gravado.nome}` +
        (gravado.concurso ? ` · concurso ${gravado.concurso}` : "") + ".");
      setPasso("Carrinho gravado. Veja os jogos ao lado ou em Meus dados.");
    } else {
      alert("Não consegui salvar o carrinho.");
    }
  }, [log, persistirCarrinho]);

  const marcarFavorito = useCallback((ligado) => {
    setSalvarFav(Boolean(ligado));
  }, []);

  const alternarFavoritoDeJogo = useCallback(async (jogo, modalidadeChave, nome) => {
    if (!jogo || !modalidadeChave) return;
    const chave = chaveJogo(jogo);
    const existente = favoritosSalvos.find(
      (f) => f.modalidade === modalidadeChave && (f.chave || chaveJogo(f.jogo)) === chave,
    );
    try {
      if (existente) {
        await api.excluirFavorito(existente.id);
        setFavoritosSalvos((prev) => prev.filter((f) => (
          f.id !== existente.id
          && !(f.modalidade === modalidadeChave && (f.chave || chaveJogo(f.jogo)) === chave)
        )));
        log("Aposta removida dos favoritos em todos os carrinhos.");
        return;
      }
      const salvo = await api.salvarFavorito({
        modalidade: modalidadeChave,
        ...jogo,
        nome: nome || nomeCarrinho,
      });
      setFavoritosSalvos((prev) => [salvo, ...prev.filter((f) => (
        f.id !== salvo.id
        && !(f.modalidade === salvo.modalidade && f.chave === salvo.chave)
      ))]);
      log("Aposta salva nos favoritos. A estrela acende em todos os carrinhos com este jogo.");
    } catch (err) {
      alert(err.message || "Não gravei o favorito.");
    }
  }, [favoritosSalvos, log, nomeCarrinho]);

  const alternarFavoritoJogo = useCallback(async (indice) => {
    const jogo = jogosRef.current[indice];
    const m = modalidadeRef.current;
    if (!jogo || !m) return;
    await alternarFavoritoDeJogo(jogo, m.chave, nomeCarrinho);
  }, [alternarFavoritoDeJogo, nomeCarrinho]);

  const adicionarFavoritoAoCarrinho = useCallback((item, opcoes = {}) => {
    const jogo = item?.jogo;
    if (!jogo) return false;
    const m = modalidades.find((x) => x.chave === item.modalidade);
    if (m && modalidadeRef.current && modalidadeRef.current.chave !== m.chave) {
      if (jogosRef.current.length) {
        if (!confirm("Essa aposta é de outra modalidade. Esvaziar o carrinho atual e trocar?")) {
          return false;
        }
        setJogos([]);
        jogosRef.current = [];
      }
      setModalidade(m);
      setDezVolante(m.min_dezenas);
      setDezLote(m.min_dezenas);
      void carregarConcursoAtual(m.chave);
    }
    if (jogosRef.current.some((j) => chaveJogo(j) === chaveJogo(jogo))) {
      if (!opcoes.silencioso) log("Essa aposta já está no carrinho.");
      return false;
    }
    const novos = [...jogosRef.current, jogo];
    setJogos(novos);
    jogosRef.current = novos;
    setSalvoLocal(false);
    if (!opcoes.silencioso) {
      log(`Favorito adicionado ao carrinho. Total: ${novos.length}.`);
      setPasso("Aposta favorita no carrinho. Monte outras ou envie.");
    }
    return true;
  }, [carregarConcursoAtual, log, modalidades]);

  const adicionarFavoritosAoCarrinho = useCallback((itens) => {
    const lista = (itens || []).filter((item) => item?.jogo);
    if (!lista.length) return 0;
    const modalidadesSel = [...new Set(lista.map((item) => item.modalidade))];
    if (modalidadesSel.length > 1) {
      alert("Selecione apostas de uma só modalidade.");
      return 0;
    }
    const alvo = modalidadesSel[0];
    let adicionados = 0;
    let pulados = 0;
    for (const item of lista) {
      const ok = adicionarFavoritoAoCarrinho(item, { silencioso: true });
      if (ok) adicionados += 1;
      else if (modalidadeRef.current?.chave !== alvo) return adicionados;
      else pulados += 1;
    }
    if (adicionados) {
      log(
        `${adicionados} favorito(s) no carrinho` +
        (pulados ? ` (${pulados} já estavam)` : "") +
        `. Total: ${jogosRef.current.length}.`,
      );
      setPasso("Apostas favoritas no carrinho. Monte outras ou envie.");
    } else if (pulados) {
      log("Essas apostas já estão no carrinho.");
    }
    return adicionados;
  }, [adicionarFavoritoAoCarrinho, log]);

  const excluirFavoritoSalvo = useCallback(async (id, opcoes = {}) => {
    if (!opcoes.silencioso && !confirm("Excluir esta aposta dos favoritos?")) return false;
    try {
      await api.excluirFavorito(id);
      setFavoritosSalvos((prev) => prev.filter((f) => f.id !== id));
      return true;
    } catch (err) {
      if (!opcoes.silencioso) alert(err.message || "Não excluí o favorito.");
      return false;
    }
  }, []);

  const excluirFavoritosSalvos = useCallback(async (ids) => {
    const lista = [...new Set((ids || []).filter((id) => id != null))];
    if (!lista.length) return 0;
    if (!confirm(
      lista.length === 1
        ? "Excluir esta aposta dos favoritos?"
        : `Excluir ${lista.length} apostas dos favoritos? Essa ação não desfaz.`,
    )) return 0;
    let apagados = 0;
    for (const id of lista) {
      if (await excluirFavoritoSalvo(id, { silencioso: true })) apagados += 1;
    }
    if (apagados) log(`${apagados} aposta(s) removida(s) dos favoritos.`);
    return apagados;
  }, [excluirFavoritoSalvo, log]);

  const excluirCarrinhoSalvo = useCallback(async (id, nome) => {
    if (!confirm(`Excluir o carrinho “${nome}”? Essa ação não desfaz.`)) return;
    try {
      await api.excluirCarrinho(id);
      setCarrinhosSalvos((prev) => prev.filter((c) => c.id !== id));
      if (carrinhoIdRef.current === id) {
        carrinhoIdRef.current = null;
        setCarrinhoIdLocal(null);
        setSalvoLocal(false);
      }
    } catch (err) {
      alert(err.message || "Não excluí o carrinho.");
    }
  }, []);

  const usarCarrinhoSalvo = useCallback((item) => {
    if (!item) return false;
    if (jogosRef.current.length) {
      if (!confirm("Substituir os jogos atuais por este carrinho salvo?")) return false;
    }
    const m = modalidades.find((x) => x.chave === item.modalidade);
    if (m) {
      setModalidade(m);
      setDezVolante(m.min_dezenas);
      setDezLote(m.min_dezenas);
      void carregarConcursoAtual(m.chave);
    }
    const jogos = item.jogos || [];
    setJogos(jogos);
    jogosRef.current = jogos;
    setNomeCarrinho(item.nome || m?.nome || "Meu carrinho");
    setTeimosinha(Number(item.teimosinha) || 0);
    setCotas(Math.max(1, Number(item.cotas) || 1));
    setSelecionadoLista(null);
    setSelecionados([]);
    setPasso("Carrinho carregado. Inspecione os jogos ao lado e envie, ou monte outro.");
    setSalvoLocal(true);
    carrinhoIdRef.current = item.id || null;
    setCarrinhoIdLocal(item.id || null);
    aplicarConcurso(item);
    log(`Carrinho “${item.nome}” carregado (${jogos.length} jogo(s)` +
      (item.concurso ? ` · criado para o concurso ${item.concurso}` : "") + ").");
    return true;
  }, [aplicarConcurso, carregarConcursoAtual, log, modalidades]);

  const reenviarCarrinhoSalvo = useCallback(async (item) => {
    const jogos = item?.jogos || [];
    if (!jogos.length) {
      alert("Este carrinho não tem jogos.");
      return;
    }
    if (!confirm(`Reenviar “${item.nome}” (${jogos.length} jogo(s)) ao site da Caixa?\nO pagamento continua no site oficial.`)) {
      return;
    }
    const aba = window.open("about:blank", "_blank");
    try {
      const dados = await api.enviar(payloadDoSalvo(item));
      if (dados.concurso) {
        log(`Reenviando “${item.nome}” ao concurso ${dados.concurso} (último sorteio ${dados.ultimo_sorteado})…`);
      } else {
        log(`Reenviando “${item.nome}”… usando a sessão já aberta no Chrome.`);
      }
      if (dados.carrinho) {
        setCarrinhosSalvos((prev) => [dados.carrinho, ...prev.filter((c) => c.id !== dados.carrinho.id)]);
      }
      if (dados.url && aba) aba.location.href = dados.url;
      else if (aba) aba.close();
      void acompanhar(dados.job_id);
    } catch (err) {
      try { aba?.close(); } catch { /* popup bloqueado */ }
      alert(err.message || "Não comecei o reenvio.");
    }
  }, [acompanhar, log]);

  const exportarCarrinhosCsv = useCallback(async (itens) => {
    const lista = (itens || []).filter((c) => (c.jogos || []).length);
    if (!lista.length) {
      alert("Selecione ao menos um carrinho com jogos.");
      return;
    }
    let ok = 0;
    for (const item of lista) {
      try {
        const blob = await api.csv(payloadDoSalvo(item));
        const slug = slugArquivo(item.nome);
        baixarBlob(
          blob,
          `apostas_${item.modalidade}_${slug}_${item.jogos.length}jogos.csv`,
        );
        ok += 1;
        if (lista.length > 1) {
          await new Promise((r) => setTimeout(r, 400));
        }
      } catch (err) {
        alert(`${item.nome}: ${err.message || "não gerei o CSV."}`);
      }
    }
    if (ok) log(`${ok} planilha(s) baixada(s).`);
  }, [log]);

  return {
    modalidades,
    modalidade,
    escolher,
    selecionados,
    toggleDezena,
    trevos,
    toggleTrevo,
    mes,
    setMes,
    time,
    setTime,
    digitados,
    setDigitados,
    dezVolante,
    setDezVolante,
    dezLote,
    setDezLote,
    qtdLote,
    setQtdLote,
    tetoSurpresinha,
    setTetoSurpresinha,
    qtdCompletar,
    setQtdCompletar,
    jogosLista,
    selecionadoLista,
    setSelecionadoLista,
    nomeCarrinho,
    setNomeCarrinho,
    salvarFav,
    setSalvarFav,
    marcarFavorito,
    teimosinha,
    setTeimosinha,
    cotas,
    setCotas,
    totais,
    logTexto,
    passo,
    numConcurso,
    setNumConcurso,
    statusResultado,
    sorteio,
    sorteio2,
    toggleSorteio,
    colunasSorteio,
    setColunasSorteio,
    trevosSorteio,
    toggleTrevoSorteio,
    mesSorteio,
    setMesSorteio,
    timeSorteio,
    setTimeSorteio,
    timeNome,
    conferencia,
    estimativa,
    confAberta,
    setConfAberta,
    histN,
    setHistN,
    histUltimo,
    setHistUltimo,
    histPremio,
    setHistPremio,
    statusEstimativa,
    tutorialAberto,
    tutorialIndice,
    setTutorialAberto,
    setTutorialIndice,
    fecharTutorial,
    erroCarga,
    concursoAtual,
    carrinhoIdLocal,
    carrinhosSalvos,
    erroCarrinhos,
    carregarCarrinhosSalvos,
    favoritosSalvos,
    favoritosDaModalidade,
    erroFavoritos,
    carregarFavoritos,
    alternarFavoritoJogo,
    alternarFavoritoDeJogo,
    adicionarFavoritoAoCarrinho,
    adicionarFavoritosAoCarrinho,
    excluirFavoritoSalvo,
    excluirFavoritosSalvos,
    salvarCarrinhoLocal,
    excluirCarrinhoSalvo,
    usarCarrinhoSalvo,
    reenviarCarrinhoSalvo,
    exportarCarrinhosCsv,
    statusVolante,
    statusSorteio,
    medias,
    linhasTabela,
    somaProj,
    cotasAtuais: cotasAtuais(),
    limparVolante,
    marcarDigitados,
    surpresinha,
    colocarCarrinho,
    removerSelecionado,
    esvaziar,
    gerarLote,
    completarCarrinho,
    importarCsv,
    simular,
    baixarPlanilha,
    enviar,
    buscarResultado,
    conferirJogos,
    estimarPremio,
  };
}
