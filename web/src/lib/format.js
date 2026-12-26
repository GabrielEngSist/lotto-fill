export const MESES = [
  "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
  "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
];

export function pad(n, largura) {
  return String(n).padStart(largura, "0");
}

export function reais(valor) {
  return Number(valor || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

export function slugArquivo(nome) {
  const limpo = String(nome || "carrinho")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-zA-Z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 40);
  return limpo || "carrinho";
}

export function chaveDezenas(dezenas) {
  return (dezenas || []).map(Number).sort((a, b) => a - b).join("-");
}

export function chaveJogo(item) {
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

export function jogoEhFavorito(favoritos, modalidade, jogo) {
  const chave = chaveJogo(jogo);
  return (favoritos || []).some(
    (f) => f.modalidade === modalidade && (f.chave || chaveJogo(f.jogo)) === chave,
  );
}

export function mesmaFaixa(a, b) {
  return String(a || "").trim().toLowerCase().replace(/\s+/g, " ")
    === String(b || "").trim().toLowerCase().replace(/\s+/g, " ");
}

export function faixasContempladas(premios) {
  return (premios || []).filter((p) => p.quantidade);
}

export function toggleNumero(lista, n, maximo) {
  if (lista.includes(n)) return lista.filter((x) => x !== n);
  if (lista.length >= maximo) return lista;
  return [...lista, n];
}

export function textoJogo(jogo, i, modalidade) {
  const nums = jogo.dezenas.map((n) => pad(n, modalidade.largura_digitos)).join(" ");
  let extra = "";
  if (jogo.extras?.mes) extra = `  ·  ${MESES[jogo.extras.mes - 1]}`;
  if (jogo.extras?.time) extra = `  ·  time ${jogo.extras.time}`;
  if (jogo.extras?.trevos) extra = `  ·  trevos ${jogo.extras.trevos.join(" ")}`;
  return `${String(i).padStart(2, "0")}  ${nums}${extra}`;
}
