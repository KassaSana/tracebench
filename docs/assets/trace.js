// Decorative signal illustration. The evidence tables below contain the measured data.
const layer = document.querySelector("#lines");
function point(u,v){
  const bell=(x,w)=>Math.exp(-((x/w)**2));
  const height=147*bell(u-.59+.15*v,.108)+56*bell(u-.29-.03*v,.097)-48*bell(u-.42+.1*v,.07)+69*bell(u-.84+.073*v,.086);
  return [600*u,241+123*v-height*(1-.52*v)+17*Math.sin(13*u+5*v)];
}
for(let i=0;i<=44;i++){
  const path = document.createElementNS("http://www.w3.org/2000/svg","path");
  const points=Array.from({length:201},(_,j)=>point(j/200,i/44).map(x=>x.toFixed(2)).join(","));
  path.setAttribute("d","M"+points.join("L"));
  path.setAttribute("opacity",i%5===0?".97":".57");
  path.setAttribute("stroke-width",i%5===0?"1.45":".84");
  layer.append(path);
}
document.querySelector("#point").setAttribute("transform","translate("+point(.585,0).join(" ")+")");
