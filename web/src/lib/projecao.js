import { faixasContempladas, mesmaFaixa, reais } from "./format.js";

export function ajustarMediaCotas(media, cotas) {
  const n = Math.max(1, Number(cotas) || 1);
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

export function mediasProjecao({ conferencia, estimativa, rateio, cotas }) {
  const n = Math.max(1, Number(cotas) || 1);
  if (conferencia?.medias_projecao?.length) {
    return conferencia.medias_projecao.map((m) => ajustarMediaCotas(m, n));
  }
  if (estimativa?.medias?.length) {
    return estimativa.medias.map((m) => ajustarMediaCotas(m, n));
  }
  const faixas = rateio || [];
  if (!faixas.length) return [];
  return faixas.map((f) => {
    const premioMedio = (Number(f.valor) || 0) / n;
    return {
      descricao: f.descricao,
      premio_medio: premioMedio,
      premio_medio_formatado: reais(premioMedio),
    };
  });
}

export function projetarPremios(premios, medias) {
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
