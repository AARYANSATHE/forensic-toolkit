const finite=(...xs)=>{if(!xs.every(Number.isFinite))throw Error('Enter finite numbers in every field.')};
const positive=(...xs)=>{finite(...xs);if(xs.some(x=>x<=0))throw Error('Values must be positive.')};
const result=x=>{if(!Number.isFinite(x))throw Error('Result exceeds numerical range.');return x};
export function rf(a,b){finite(a,b);if(a<0||b<=0||a>b)throw Error('Require 0 ≤ spot ≤ front and front > 0.');return a/b}
export function dilution(a,b,v){positive(a,b,v);if(b>a)throw Error('Target cannot exceed stock.');return result(b/a*v)}
export function molarity(g,mw,l){positive(g,mw,l);return result(g/mw/l)}
export function beer(abs,epsilon,path){finite(abs);positive(epsilon,path);if(abs<0)throw Error('Absorbance cannot be negative.');return result(abs/epsilon/path)}
export function concentration(mg,ml){finite(mg);positive(ml);if(mg<0)throw Error('Mass cannot be negative.');return result(mg/ml*1000)}
export function dna(abs,factor){finite(abs);positive(factor);if(abs<0)throw Error('Absorbance cannot be negative.');return result(abs*50*factor)}
export function dnaMass(c,v){positive(c,v);return result(c*v)}
export function lr(a,b){finite(a,b);if(a<0||a>1||b<=0||b>1)throw Error('Probabilities must be 0–1; denominator must exceed zero.');return result(a/b)}
export function posterior(prior,ratio){finite(prior,ratio);if(prior<=0||prior>=1||ratio<0)throw Error('Prior must be strictly between 0 and 1; LR nonnegative.');return ratio===0?0:1/(1+(1-prior)/prior/ratio)}
export async function digest(bytes,algorithm='SHA-256'){if(!['SHA-256','SHA-1','SHA-512'].includes(algorithm))throw Error('Unsupported algorithm');return Array.from(new Uint8Array(await globalThis.crypto.subtle.digest(algorithm,bytes)),b=>b.toString(16).padStart(2,'0')).join('')}
