const ITENS = [
  { id: "loterias", rotulo: "Loterias", Icone: IconeVolante },
  { id: "dados", rotulo: "Meus dados", Icone: IconePasta },
  { id: "estatisticas", rotulo: "Estatísticas", Icone: IconeGrafico },
];

function IconeVolante() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" strokeWidth="1.8" />
      <circle cx="12" cy="12" r="2.2" fill="currentColor" />
      <path d="M12 3.5v4M12 16.5v4M3.5 12h4M16.5 12h4" stroke="currentColor" strokeWidth="1.8" />
    </svg>
  );
}

function IconePasta() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path
        d="M4 7.5A1.5 1.5 0 0 1 5.5 6H10l1.6 1.8H18.5A1.5 1.5 0 0 1 20 9.3v7.2A1.5 1.5 0 0 1 18.5 18h-13A1.5 1.5 0 0 1 4 16.5z"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.8"
      />
    </svg>
  );
}

function IconeGrafico() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M5 19V9M12 19V5M19 19v-7" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
    </svg>
  );
}

export function NavApp({ pagina, onPagina, colapsada, onColapsar }) {
  return (
    <nav className="nav-app" aria-label="Áreas do aplicativo">
      <button
        type="button"
        className="nav-recolher"
        aria-label={colapsada ? "Mostrar nomes do menu" : "Recolher menu"}
        onClick={onColapsar}
      >
        <span aria-hidden="true">{colapsada ? "»" : "«"}</span>
        <span className="nav-rotulo">Menu</span>
      </button>
      {ITENS.map((item) => (
        <button
          key={item.id}
          type="button"
          className={pagina === item.id ? "nav-item ativa" : "nav-item"}
          aria-current={pagina === item.id ? "page" : undefined}
          onClick={() => onPagina(item.id)}
        >
          <item.Icone />
          <span className="nav-rotulo">{item.rotulo}</span>
        </button>
      ))}
    </nav>
  );
}
