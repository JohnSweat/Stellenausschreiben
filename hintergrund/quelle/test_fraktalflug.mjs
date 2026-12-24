// Prueft die reinen Rechnungen aus features/fraktalflug.js. Aufruf: node --test hintergrund/quelle/test_fraktalflug.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
globalThis.window=globalThis;
await import('../../features/fraktalflug.js');
const {schichten,tiefeZurMenge,farbreihe,sichtfeld,solltempo}=window.ccFlug;

test('schichten: erste Runde zeigt nur die ganze Menge',()=>{
  assert.deepEqual(schichten(0,50),[{tiefe:0,anteil:1}]);
  assert.deepEqual(schichten(49,50),[{tiefe:49,anteil:1}]);
});
test('schichten: nach der Runde weicher Wechsel von der Kopie zur ganzen Menge',()=>{
  assert.deepEqual(schichten(50,50),[{tiefe:50,anteil:1}]);
  assert.deepEqual(schichten(51,50),[{tiefe:51,anteil:1},{tiefe:1,anteil:1/3}]);
  assert.deepEqual(schichten(53,50),[{tiefe:3,anteil:1}]);
  assert.deepEqual(schichten(100,50),[{tiefe:50,anteil:1}]);
});
test('tiefeZurMenge: nur nah an der ganzen Menge oder an der Kopie',()=>{
  assert.equal(tiefeZurMenge(5,50),5);
  assert.equal(tiefeZurMenge(30,50),null);
  assert.equal(tiefeZurMenge(51,50),1);
});
test('farbreihe: ein ganzer Umlauf ergibt dieselben Farben',()=>{
  const farben={dunkel:[[0,0,0],[90,0,30]],hell:[[200,200,200],[255,220,240]]};
  assert.deepEqual(farbreihe(farben,0,0),farbreihe(farben,1,0));
  assert.notDeepEqual(farbreihe(farben,0,0).rgba,farbreihe(farben,.5,0).rgba);
  assert.ok(farbreihe(farben,0,1).mittel[0]>farbreihe(farben,0,0).mittel[0]);
});
test('sichtfeld: die kurze Seite zeigt immer die ganze Weite',()=>{
  assert.deepEqual(sichtfeld(200,100,2),[2,1]);
  assert.deepEqual(sichtfeld(100,300,2),[1,3]);
});
test('solltempo: bremst ohne fertige Stufe bis zum Stillstand',()=>{
  const voll=solltempo(4.2,0,true);
  assert.ok(voll>0);
  assert.equal(solltempo(4.98,0,false),0);
  assert.ok(solltempo(4.8,0,false)<voll);
  assert.ok(solltempo(4.2,10,true)<voll);
});
