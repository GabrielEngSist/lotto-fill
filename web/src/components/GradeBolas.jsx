import { pad } from "../lib/format.js";

export function GradeBolas({
  min,
  max,
  largura,
  marcadas,
  onToggle,
  marcadaClass = "marcada",
  cor,
}) {
  const itens = [];
  for (let n = min; n <= max; n += 1) itens.push(n);
  return (
    <div className="bolas" role="group">
      {itens.map((n) => {
        const on = marcadas.includes(n);
        return (
          <button
            key={n}
            type="button"
            className={`bola ${on ? marcadaClass : ""}`}
            style={on && cor ? { background: cor, borderColor: "transparent" } : undefined}
            onClick={() => onToggle(n)}
          >
            {pad(n, largura)}
          </button>
        );
      })}
    </div>
  );
}
