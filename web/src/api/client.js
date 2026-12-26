async function lerJson(res) {
  const dados = await res.json().catch(() => ({}));
  if (!res.ok) {
    const erro = new Error(dados.erro || "Falha na API");
    erro.status = res.status;
    erro.dados = dados;
    throw erro;
  }
  return dados;
}

function post(body) {
  return {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  };
}

export const api = {
  modalidades: () => fetch("/api/modalidades").then(lerJson),
  parseCsv: (body) => fetch("/api/parse-csv", post(body)).then(lerJson),
  surpresinha: (body) => fetch("/api/surpresinha", post(body)).then(lerJson),
  completarSurpresinhas: (body) => fetch("/api/completar-surpresinhas", post(body)).then(lerJson),
  simular: (body) => fetch("/api/simular", post(body)).then(lerJson),
  resultado: (body) => fetch("/api/resultado", post(body)).then(lerJson),
  conferir: (body) => fetch("/api/conferir", post(body)).then(lerJson),
  estimar: (body) => fetch("/api/estimar", post(body)).then(lerJson),
  enviar: (body) => fetch("/api/enviar", post(body)).then(lerJson),
  job: (id) => fetch(`/api/jobs/${id}`).then(lerJson),
  carrinhos: (modalidade) => {
    const q = modalidade ? `?modalidade=${encodeURIComponent(modalidade)}` : "";
    return fetch(`/api/carrinhos${q}`).then(lerJson);
  },
  salvarCarrinho: (body) => fetch("/api/carrinhos", post(body)).then(lerJson),
  obterCarrinho: (id) => fetch(`/api/carrinhos/${id}`).then(lerJson),
  excluirCarrinho: (id) => fetch(`/api/carrinhos/${id}`, { method: "DELETE" }).then(lerJson),
  favoritos: (modalidade) => {
    const q = modalidade ? `?modalidade=${encodeURIComponent(modalidade)}` : "";
    return fetch(`/api/favoritos${q}`).then(lerJson);
  },
  salvarFavorito: (body) => fetch("/api/favoritos", post(body)).then(lerJson),
  excluirFavorito: (id) => fetch(`/api/favoritos/${id}`, { method: "DELETE" }).then(lerJson),
  concursoAtual: (modalidade) => {
    const q = modalidade ? `?modalidade=${encodeURIComponent(modalidade)}` : "";
    return fetch(`/api/concurso-atual${q}`).then(lerJson);
  },
  estatisticas: (modalidade) => {
    const q = modalidade ? `?modalidade=${encodeURIComponent(modalidade)}` : "";
    return fetch(`/api/estatisticas${q}`).then(lerJson);
  },
  atualizarEstatisticas: (body) => fetch("/api/estatisticas/atualizar", post(body)).then(lerJson),
  async csv(body) {
    const res = await fetch("/api/csv", post(body));
    if (!res.ok) {
      const dados = await res.json().catch(() => ({}));
      throw new Error(dados.erro || "Não gerei a planilha.");
    }
    return res.blob();
  },
  vivo() {
    return fetch("/api/vivo", { method: "POST", keepalive: true }).catch(() => {});
  },
  sair() {
    navigator.sendBeacon("/api/sair");
  },
};
