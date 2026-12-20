export class Input {
  private keys = new Set<string>();
  onAnyInput?: () => void;

  constructor() {
    window.addEventListener('keydown', (e) => {
      this.keys.add(e.code);
      this.onAnyInput?.();
    });
    window.addEventListener('keyup', (e) => {
      this.keys.delete(e.code);
    });
    window.addEventListener('blur', () => this.keys.clear());
  }

  down(...codes: string[]) {
    return codes.some((c) => this.keys.has(c));
  }

  clear() {
    this.keys.clear();
  }

  axis(neg: string[], pos: string[]) {
    return (this.down(...pos) ? 1 : 0) - (this.down(...neg) ? 1 : 0);
  }
}
