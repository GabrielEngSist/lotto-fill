import { Carrinho } from "../components/Carrinho.jsx";
import { Conferir } from "../components/Conferir.jsx";
import { Pills } from "../components/Pills.jsx";
import { Volante } from "../components/Volante.jsx";

export function Loterias({ s }) {
  return (
    <>
      <Pills modalidades={s.modalidades} ativa={s.modalidade?.chave} onEscolher={s.escolher} />
      {s.erroCarga && <p className="ajuda aviso-erro">{s.erroCarga}</p>}
      <main className="grade">
        <Volante s={s} />
        <Carrinho s={s} />
        <Conferir s={s} />
      </main>
      <footer className="rodape">
        <p data-tip="Resumo do que falta fazer. Os detalhes do envio e da simulação aparecem na caixa preta abaixo.">{s.passo}</p>
        <pre data-tip="Aqui entram avisos, a simulação completa e o andamento do envio ao site da Caixa.">{s.logTexto}</pre>
      </footer>
    </>
  );
}
