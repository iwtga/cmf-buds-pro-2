// Faithful port of BudsLink _decodeEqFloat + _parseCustomEq, fed the REAL C044 payload.
function _decodeEqFloat(bytes){
  const arr=new Uint8Array(4); arr[0]=bytes[3];arr[1]=bytes[2];arr[2]=bytes[1];arr[3]=bytes[0];
  const view=new DataView(arr.buffer);
  const isNeg=arr[0]===0&&arr[1]===0&&arr[2]===0&&(arr[3]&0x80)===0x80;
  if(isNeg){arr[3]&=0x7F;return -view.getFloat32(0,false);}
  return view.getFloat32(0,false);
}
function parseCustomEq(payload){
  if(!payload||payload.length<45){console.log("DROPPED: too short");return null;}
  const levels=[];
  for(let band=0;band<3;band++){const o=6+band*13;levels.push(_decodeEqFloat(payload.slice(o,o+4)));}
  const clamp=v=>Math.min(6,Math.max(-6,v));
  return [clamp(levels[2]),clamp(levels[0]),clamp(levels[1])]; // [Bass,Mid,Treble]
}
const hex="030000c0c0010000000000007544c3f5283f020000c04000c05a450000803f000000c0c000000c43cdcc4c3f000000000000000000";
const payload=Uint8Array.from(hex.match(/../g).map(h=>parseInt(h,16)));
console.log("payload len:",payload.length);
const r=parseCustomEq(payload);
console.log("decoded [Bass,Mid,Treble] =",r);
console.log(JSON.stringify(r)==="[-6,0,6]"?"PASS ✓ matches expected -6/0/+6":"MISMATCH");
