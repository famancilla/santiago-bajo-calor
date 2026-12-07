import {simulate} from './sim-engine';
const ctx=self as unknown as {onmessage:(e:MessageEvent)=>void;postMessage:(v:unknown)=>void};
ctx.onmessage=async e=>{try{ctx.postMessage(await simulate(e.data))}catch(error){ctx.postMessage({error:error instanceof Error?error.message:String(error)})}};
