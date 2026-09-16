export function Tip({ texto }) {
  return (
    <span className="tip" tabIndex={0} data-tip={texto}>?</span>
  );
}

export function DicaBolha({ visivel, texto, x, y }) {
  if (!visivel) return null;
  return (
    <div className="dica-bolha" style={{ top: y, left: x }} role="tooltip">
      {texto}
    </div>
  );
}
