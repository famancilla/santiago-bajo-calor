import {test} from 'node:test';import assert from 'node:assert/strict';import {pairs,ranks,spearman,histogram,moranPoints} from '../src/analysis/statistics.ts';
test('rank ties and null handling',()=>{assert.deepEqual(ranks([3,1,1]),[3,1.5,1.5]);assert.deepEqual(pairs([1,null,3],[3,2,1],[0,1,2]),[[1,3],[3,1]]);assert.equal(spearman([[1,3],[3,1]]),-1);assert.equal(spearman([[1,3],[1,1]]),null)});
test('histogram preserves all observations',()=>{assert.equal(histogram([0,1,2,3],3).reduce((s,b)=>s+b.n,0),4);assert.equal(histogram([2,2])[0].n,2)});
test('Moran standardization remains metropolitan',()=>{const p=moranPoints([1,2,3],['1','2','3'],{'1':{knn:[0,0,0,'LL',-.5]}},[0],'knn');assert.ok(Math.abs(p[0].value[0]+Math.sqrt(1.5))<1e-12);assert.equal(p[0].value[1],-.5)});
