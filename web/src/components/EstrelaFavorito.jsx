export function EstrelaFavorito({ ligado, onClick }) {
  return (
    <button
      type="button"
      className={ligado ? "btn-fav ligado" : "btn-fav"}
      aria-pressed={ligado}
      aria-label={ligado ? "Remover dos favoritos" : "Salvar como favorito"}
      data-tip={
        ligado
          ? "Esta aposta já está nos favoritos. Clique para tirar. O mesmo jogo em outros carrinhos também deixa de ser favorito."
          : "Marcar este jogo como favorito. Se ele existir em outros carrinhos, a estrela acende neles também."
      }
      onClick={(ev) => {
        ev.stopPropagation();
        onClick();
      }}
    >
      {ligado ? "★" : "☆"}
    </button>
  );
}
