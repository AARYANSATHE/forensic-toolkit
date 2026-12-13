import * as c from './calculations.mjs';
const modules=[
['chemistry','Forensic chemistry',[
['TLC retention factor',['Spot distance (cm)','Solvent front (cm)'],c.rf,'','Rf = spot / front.'],
['Solution dilution',['Stock concentration','Target concentration (same units)','Final volume (mL)'],c.dilution,'mL stock','C1V1 = C2V2; dilute to final volume.'],
['Molarity',['Solute mass (g)','Molar mass (g/mol)','Final solution volume (L)'],c.molarity,'mol/L','M = mass / molar mass / volume.'],
['Beer–Lambert law',['Absorbance','Molar absorptivity (L/mol/cm)','Path length (cm)'],c.beer,'mol/L','c = A/(εl); assumes linear absorbance range.']]],
['toxicology','Forensic toxicology',[
['Mass concentration',['Analyte mass (mg)','Solution volume (mL)'],c.concentration,'mg/L','Mass / volume × 1000. Not a toxicity or dose interpretation.']]],
['biology','Forensic biology',[
['dsDNA UV concentration',['A260 (1 cm equivalent)','Dilution factor'],c.dna,'ng/µL','Approximation: A260 × 50 × dilution factor; contaminants can bias results.'],
['DNA mass',['DNA concentration (ng/µL)','Volume (µL)'],c.dnaMass,'ng','Mass = concentration × volume.'],
['DNA dilution',['Stock DNA (ng/µL)','Target DNA (ng/µL)','Final volume (µL)'],c.dilution,'µL stock','Dilute to final volume.']]],
['statistics','Forensic statistics',[
['Likelihood ratio',['P(E | H1)','P(E | H2)'],c.lr,'','LR = P(E|H1)/P(E|H2); probabilities 0–1. Not probability of guilt.'],
['Bayesian posterior',['Prior probability of H1 (0–1)','Likelihood ratio'],c.posterior,'','Two exhaustive mutually exclusive hypotheses; posterior odds = prior odds × LR. Educational only.']]]];
const make=(tag,text)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;return e};
for(const [id,title,items] of modules){const section=make('section'),h=make('h2',title),grid=make('div');h.id=id;grid.className='grid';section.append(h,grid);for(const [name,fields,fn,unit,note] of items){const card=make('article'),form=make('form'),out=make('output');out.setAttribute('aria-live','polite');card.append(make('h3',name));const inputs=fields.map(field=>{const label=make('label',field),input=make('input');input.type='number';input.step='any';input.required=true;label.append(input);form.append(label);return input});const button=make('button','Calculate');form.append(button,out);form.addEventListener('submit',e=>{e.preventDefault();try{out.textContent=Number(fn(...inputs.map(i=>i.valueAsNumber)).toPrecision(8))+' '+unit}catch(err){out.textContent=err.message}});card.append(form,make('small',note));grid.append(card)}document.getElementById('modules').append(section)}
const el=id=>document.getElementById(id);
el('hash').onclick=async()=>{const f=el('file').files[0],out=el('hashout'),expected=el('expected').value.trim().toLowerCase();if(!f){out.textContent='Select a file.';return}if(f.size>64*1024*1024){out.textContent='File exceeds 64 MiB.';return}if(expected&&!/^[a-f0-9]{64}$/.test(expected)){out.textContent='Expected SHA-256 must be 64 hexadecimal characters.';return}el('hash').disabled=true;try{out.textContent='Calculating…';const bytes=await f.arrayBuffer(),sha=await c.digest(bytes);out.textContent=['Name: '+f.name,'Size: '+f.size+' bytes','Browser MIME: '+(f.type||'unknown'),'Modified: '+new Date(f.lastModified).toISOString(),'SHA-256: '+sha,'SHA-512: '+await c.digest(bytes,'SHA-512'),'SHA-1 (legacy): '+await c.digest(bytes,'SHA-1'),expected?'SHA-256 comparison: '+(sha===expected?'MATCH':'MISMATCH'):''].filter(Boolean).join('\n')}catch(e){out.textContent='Unable to inspect file. Use HTTPS or localhost in a modern browser.'}finally{el('hash').disabled=false}};
