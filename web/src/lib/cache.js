const CACHE_RESULTADOS = "lottofill-resultados-v1";

function chaveCacheResultado(modalidade, numero) {
  return `${modalidade}:${numero}`;
}

export function lerCacheResultados() {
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

export function guardarResultadoCache(modalidade, dados) {
  if (!dados?.encontrado || !dados.numero) return;
  const mapa = lerCacheResultados();
  mapa[chaveCacheResultado(modalidade, dados.numero)] = dados;
  gravarCacheResultados(mapa);
}

export function cacheDaModalidade(modalidade) {
  const prefixo = `${modalidade}:`;
  return Object.entries(lerCacheResultados())
    .filter(([chave, item]) => chave.startsWith(prefixo) && item?.encontrado && item.numero)
    .map(([, item]) => item);
}
