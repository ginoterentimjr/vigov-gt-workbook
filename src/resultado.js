// Resultado ao vivo da aula inaugural: contagens por módulo, atualizadas a cada 10 segundos.
(function(){
"use strict";
var C=window.WB||{},API=C.api,alvo=document.querySelectorAll("[data-res]");if(!alvo.length||!API)return;
var M=window.AULA_MODS||{};
function barras(el,dados,ordem){
  var v=dados.votos||{},mx=1;ordem.forEach(function(k){mx=Math.max(mx,v[k]||0)});
  var l=ordem.slice().sort(function(a,b){return (v[b]||0)-(v[a]||0)});
  el.querySelector("[data-res-n]").textContent=dados.pessoas===1?"1 pessoa registrou a trilha":(dados.pessoas||0)+" pessoas registraram a trilha";
  el.querySelector("[data-res-l]").innerHTML=l.map(function(k){var m=M[k]||{};return '<div class="res__l"><span>'+(m.n||k)+'</span><span class="res__b"><i style="width:'+Math.round(100*(v[k]||0)/mx)+'%;background:'+(m.c||"#B04A1C")+'"></i></span><span class="res__v">'+(v[k]||0)+'</span></div>'}).join("");
}
function ler(){
  fetch(API,{method:"POST",headers:{"Content-Type":"text/plain;charset=utf-8"},body:JSON.stringify({acao:"apuracao"}),redirect:"follow"}).then(function(r){return r.json()}).then(function(r){
    if(!r||!r.ok)return;
    Array.prototype.forEach.call(alvo,function(el){var t=el.getAttribute("data-res");barras(el,r[t],window.AULA_ORDEM[t]);var h=el.querySelector("[data-res-h]");if(h)h.textContent="Atualizado às "+String(r.hora).slice(11,16)+".";});
  }).catch(function(){});
}
ler();setInterval(function(){if(!document.hidden)ler()},10000);
})();
