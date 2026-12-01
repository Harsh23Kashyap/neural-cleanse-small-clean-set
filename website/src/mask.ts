// Paints a saved mask from its 8-bit levels: one canvas pixel per mask cell, ink at the level's opacity.
const darkScheme = window.matchMedia("(prefers-color-scheme: dark)");

function inkRgb(): [number, number, number] {
  const raw = getComputedStyle(document.documentElement).getPropertyValue("--mask-ink").trim().split(/\s+/).map(Number);
  return raw.length === 3 && raw.every((n) => Number.isFinite(n)) ? [raw[0], raw[1], raw[2]] : [28, 27, 25];
}

export function paintMask(canvas: HTMLCanvasElement, hex: string): void {
  const side = Math.round(Math.sqrt(hex.length / 2));
  canvas.width = side;
  canvas.height = side;
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  const img = ctx.createImageData(side, side);
  const [r, g, b] = inkRgb();
  for (let i = 0; i < side * side; i++) {
    img.data[i * 4] = r;
    img.data[i * 4 + 1] = g;
    img.data[i * 4 + 2] = b;
    img.data[i * 4 + 3] = parseInt(hex.slice(i * 2, i * 2 + 2), 16);
  }
  ctx.putImageData(img, 0, 0);
}

export function paintAll(root: ParentNode): void {
  root.querySelectorAll<HTMLCanvasElement>("canvas[data-mask]").forEach((c) => paintMask(c, c.dataset.mask ?? ""));
}

export function repaintOnSchemeChange(root: ParentNode): void {
  darkScheme.addEventListener("change", () => paintAll(root));
}
