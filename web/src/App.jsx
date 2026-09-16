import { useCallback, useEffect, useState } from "react";
import { Carrinho } from "./components/Carrinho.jsx";
import { Conferir } from "./components/Conferir.jsx";
import { Pills } from "./components/Pills.jsx";
import { DicaBolha } from "./components/Tip.jsx";
import { Tutorial } from "./components/Tutorial.jsx";
import { Volante } from "./components/Volante.jsx";
import { useLottoFill } from "./hooks/useLottoFill.js";
import { TUTORIAL_PASSOS } from "./lib/tutorial.js";

export default function App() {
  const s = useLottoFill();
  const [dica, setDica] = useState({ visivel: false, texto: "", x: 8, y: 8 });

  const esconder = useCallback(() => setDica((d) => ({ ...d, visivel: false })), []);

  const posicionar = useCallback((el, texto) => {
    const r = el.getBoundingClientRect();
    const largura = Math.min(320, window.innerWidth - 16);
    const altura = 80;
    let top = r.top - altura - 10;
    if (top < 8) top = r.bottom + 10;
    let left = r.left + r.width / 2 - largura / 2;
    left = Math.max(8, Math.min(left, window.innerWidth - largura - 8));
    setDica({ visivel: true, texto, x: left, y: top });
  }, []);

  useEffect(() => {
    const alvo = (ev) => ev.target.closest?.("[data-tip]") || null;
    const over = (ev) => {
      if (s.tutorialAberto) return;
      const el = alvo(ev);
      if (el) posicionar(el, el.getAttribute("data-tip"));
    };
    const out = (ev) => {
      const el = alvo(ev);
      if (!el) return;
      if (el.contains(ev.relatedTarget)) return;
      esconder();
    };
    const focusin = (ev) => {
      if (ev.target.classList?.contains("tip")) posicionar(ev.target, ev.target.getAttribute("data-tip"));
    };
    const tecla = (ev) => {
      if (ev.key === "Escape" && s.tutorialAberto) s.fecharTutorial();
    };
    document.addEventListener("pointerover", over);
    document.addEventListener("pointerout", out);
    document.addEventListener("focusin", focusin);
    document.addEventListener("focusout", esconder);
    window.addEventListener("scroll", esconder, true);
    document.addEventListener("keydown", tecla);
    return () => {
      document.removeEventListener("pointerover", over);
      document.removeEventListener("pointerout", out);
      document.removeEventListener("focusin", focusin);
      document.removeEventListener("focusout", esconder);
      window.removeEventListener("scroll", esconder, true);
      document.removeEventListener("keydown", tecla);
    };
  }, [esconder, posicionar, s.fecharTutorial, s.tutorialAberto]);

  return (
    <>
      <header className="topo">
        <div className="topo-linha">
          <div>
            <p className="marca">CAIXA</p>
            <h1>Loterias Online</h1>
            <p className="sub">Monte o volante aqui. O pagamento continua no site oficial. Fechar esta aba encerra o aplicativo.</p>
          </div>
          <button
            type="button"
            className="btn amarelo"
            data-tip="Abre o passo a passo com exemplos. Vale a pena na primeira vez."
            onClick={() => {
              s.setTutorialIndice(0);
              s.setTutorialAberto(true);
            }}
          >
            Como usar
          </button>
        </div>
      </header>
      <div className="faixa" />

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

      <DicaBolha visivel={dica.visivel && !s.tutorialAberto} texto={dica.texto} x={dica.x} y={dica.y} />
      <Tutorial
        aberto={s.tutorialAberto}
        indice={s.tutorialIndice}
        onIndice={(i) => s.setTutorialIndice(Math.max(0, Math.min(i, TUTORIAL_PASSOS.length - 1)))}
        onFechar={s.fecharTutorial}
      />
    </>
  );
}
