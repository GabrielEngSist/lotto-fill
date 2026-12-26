import { useCallback, useEffect, useState } from "react";
import { NavApp } from "./components/NavApp.jsx";
import { DicaBolha } from "./components/Tip.jsx";
import { Tutorial } from "./components/Tutorial.jsx";
import { useLottoFill } from "./hooks/useLottoFill.js";
import { TUTORIAL_PASSOS } from "./lib/tutorial.js";
import { Estatisticas } from "./pages/Estatisticas.jsx";
import { Loterias } from "./pages/Loterias.jsx";
import { MeusDados } from "./pages/MeusDados.jsx";

export default function App() {
  const s = useLottoFill();
  const [pagina, setPagina] = useState("loterias");
  const [colapsada, setColapsada] = useState(() => {
    try {
      return localStorage.getItem("lottofill-nav-colapsada") === "1";
    } catch {
      return false;
    }
  });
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

  useEffect(() => {
    if (pagina === "dados") {
      void s.carregarCarrinhosSalvos();
      void s.carregarFavoritos();
    }
    if (pagina === "estatisticas") {
      void s.carregarFavoritos();
    }
  }, [pagina, s.carregarCarrinhosSalvos, s.carregarFavoritos]);

  const colapsar = useCallback(() => {
    setColapsada((atual) => {
      const proximo = !atual;
      try {
        localStorage.setItem("lottofill-nav-colapsada", proximo ? "1" : "0");
      } catch {
        /* modo privado */
      }
      return proximo;
    });
  }, []);

  const usarNaLoterias = useCallback((item) => {
    if (!s.usarCarrinhoSalvo(item)) return;
    setPagina("loterias");
  }, [s]);

  const usarFavoritoNaLoterias = useCallback((item) => {
    s.adicionarFavoritoAoCarrinho(item);
    setPagina("loterias");
  }, [s]);

  const usarFavoritosNaLoterias = useCallback((itens) => {
    s.adicionarFavoritosAoCarrinho(itens);
    setPagina("loterias");
  }, [s]);

  return (
    <div className={colapsada ? "app-shell nav-curta" : "app-shell"}>
      <NavApp pagina={pagina} onPagina={setPagina} colapsada={colapsada} onColapsar={colapsar} />
      <div className="app-conteudo">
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

        {pagina === "loterias" && <Loterias s={s} />}
        {pagina === "dados" && (
          <MeusDados
            s={s}
            onUsar={usarNaLoterias}
            onUsarFavorito={usarFavoritoNaLoterias}
            onUsarFavoritos={usarFavoritosNaLoterias}
          />
        )}
        {pagina === "estatisticas" && <Estatisticas s={s} />}
      </div>

      <DicaBolha visivel={dica.visivel && !s.tutorialAberto} texto={dica.texto} x={dica.x} y={dica.y} />
      <Tutorial
        aberto={s.tutorialAberto}
        indice={s.tutorialIndice}
        onIndice={(i) => s.setTutorialIndice(Math.max(0, Math.min(i, TUTORIAL_PASSOS.length - 1)))}
        onFechar={s.fecharTutorial}
      />
    </div>
  );
}
