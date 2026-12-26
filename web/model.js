// The same model as in src/lithium/model.py. A test checks that both give equal results.
export const RULES = ['label', 'gaps', 'score', 'all']
class Luck {
  constructor(seed) { this.s = Math.imul(seed, 2654435761) >>> 0 }
  u() { this.s = (this.s + 0x6D2B79F5) >>> 0; let t = this.s; t = Math.imul(t ^ t >>> 15, t | 1) >>> 0; t = (t ^ t + (Math.imul(t ^ t >>> 7, t | 61) >>> 0)) >>> 0; return ((t ^ t >>> 14) >>> 0) / 4294967296 }
  n() { const a = this.u(), b = this.u(); return Math.sqrt(-2 * Math.log(1 - a)) * Math.cos(2 * Math.PI * b) }
}
export function truck(c, seed, n = c.packs) {
  const r = new Luck(seed), out = [], pre = c.mix.map((_, i) => c.mix.slice(0, i + 1).reduce((a, b) => a + b, 0))
  for (let i = 0; i < n; i++) {
    const x = r.u(); let s = 0; while (s < 2 && x > pre[s]) s++
    const iron = r.u() < c.iron[s], kg = c.kg[s][0] + (c.kg[s][1] - c.kg[s][0]) * r.u(), rows = c[iron ? 'cells_iron' : 'cells_nickel'][s], row = rows[Math.floor(r.u() * rows.length)], v = c[iron ? 'volt_iron' : 'volt_nickel'], weak = r.u() < c.weak, drop = r.u()
    const volts = row * (v[0] + (v[1] - v[0]) * r.u()) * (weak ? 1 - .35 * drop : 1), d = c[iron ? 'dense_iron' : 'dense_nickel'], dense = d[0] + d[1] * r.n(), says = r.u() < c.label, wrong = r.u() < c.label_wrong
    out.push({ id: i, s, iron, kg, volts, dense, label: !says ? 0 : iron !== wrong ? 1 : -1 })
  }
  return out
}
const fits = (c, p, iron) => { const [lo, hi] = c[iron ? 'volt_iron' : 'volt_nickel']; return Math.exp(-Math.min(...c[iron ? 'cells_iron' : 'cells_nickel'][p.s].map(k => Math.max(k * lo - p.volts, p.volts - k * hi, 0)))) }
export const chance = (c, w, p) => { const x = [1, +(p.s === 0), +(p.s === 1), p.dense - 1.7, fits(c, p, true) - fits(c, p, false), p.label]; return 1 / (1 + Math.exp(-x.reduce((a, v, i) => a + v * w[i], 0))) }
export function decide(c, w, rule, p) {
  if (rule === 'all') return 'test'
  if (rule !== 'score') return p.label ? p.label > 0 ? 'iron' : 'nickel' : rule === 'gaps' ? 'test' : c.iron[p.s] > .5 ? 'iron' : 'nickel'
  const q = chance(c, w, p), a = (1 - q) * c.lose_nickel * p.kg, b = q * c.clean_iron * p.kg; return Math.min(a, b) > c.test ? 'test' : a < b ? 'iron' : 'nickel'
}
export const bill = (c, p, how) => how === 'test' ? c.test : p.iron === (how === 'iron') ? 0 : p.kg * (p.iron ? c.clean_iron : c.lose_nickel)
export function play(c, w, rule, ps) { const hows = ps.map(p => decide(c, w, rule, p)); return { hows, cost: ps.reduce((a, p, i) => a + bill(c, p, hows[i]), 0), tests: hows.filter(h => h === 'test').length, wrong: ps.filter((p, i) => hows[i] !== 'test' && p.iron !== (hows[i] === 'iron')).length } }
