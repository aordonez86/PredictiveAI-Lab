/** Explicit design-token audit. WCAG checks are bounded to supplied evidence. */
export type Cue = {
  id: string; foreground: string; background: string;
  kind: 'text' | 'large-text' | 'graphic'; colorOnly?: boolean;
};
export type Result = { id: string; ratio: number; minimum: number; issues: string[] };

export function rgb(hex: string): number[] {
  if (!/^#[0-9a-f]{6}$/i.test(hex)) throw new Error(`Invalid opaque sRGB: ${hex}`);
  return [1, 3, 5].map(i => Number.parseInt(hex.slice(i, i+2), 16)/255);
}
export function luminance(hex: string): number {
  const linear = rgb(hex).map(x => x <= .04045 ? x/12.92 : ((x+.055)/1.055)**2.4);
  return .2126*linear[0]+.7152*linear[1]+.0722*linear[2];
}
export function contrast(a: string, b: string): number {
  const x=luminance(a), y=luminance(b);
  return (Math.max(x,y)+.05)/(Math.min(x,y)+.05);
}
export function audit(cues: Cue[]): Result[] {
  const ids=new Set<string>();
  return cues.map(cue => {
    if (!cue.id || ids.has(cue.id)) throw new Error('Missing or duplicate cue identifier');
    ids.add(cue.id);
    if (!['text','large-text','graphic'].includes(cue.kind)) throw new Error('Unsupported cue kind');
    if (cue.colorOnly!==undefined && typeof cue.colorOnly!=='boolean') throw new Error('Invalid colorOnly flag');
    const minimum=cue.kind==='text'?4.5:3;
    const ratio=contrast(cue.foreground,cue.background);
    const issues=[];
    if (ratio<minimum) issues.push('insufficient-contrast');
    if (cue.colorOnly===true) issues.push('color-only-meaning');
    if (cue.colorOnly===undefined) issues.push('color-independence-not-reviewed');
    return {id:cue.id,ratio,minimum,issues};
  });
}
export function recommend(background: string, current: string, candidates: string[], minimum: number): string | null {
  // Choose the nearest eligible color in normalized sRGB space. This is a design heuristic.
  const base=rgb(current);
  const feasible=candidates.filter(c=>contrast(c,background)>=minimum);
  const distance=(c:string)=>rgb(c).reduce((sum,x,i)=>sum+(x-base[i])**2,0);
  return feasible.sort((a,b)=>distance(a)-distance(b)||a.localeCompare(b))[0]??null;
}
