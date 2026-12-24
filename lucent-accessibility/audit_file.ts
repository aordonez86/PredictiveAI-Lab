import {readFileSync} from 'node:fs';
import {audit,type Cue} from './lucent.ts';
const path=process.argv[2];
if (!path) throw new Error('Usage: node audit_file.ts cues.json');
const input=JSON.parse(readFileSync(path,'utf8'));
if (!Array.isArray(input)) throw new Error('Expected a JSON array of design cues');
console.log(JSON.stringify(audit(input as Cue[]),null,2));
