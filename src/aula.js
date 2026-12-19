// Aula inaugural: mostra o bloco da turma escolhida, evita módulo repetido e só abre a frase de cada escolha preenchida.
(function(){
"use strict";
function $(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))}
var turma=document.querySelector('[data-k="a.turma"]');if(!turma)return;
function atualizar(){
  var t=turma.value||"";
  $("[data-turma]").forEach(function(b){b.hidden=!(t&&t.indexOf(b.getAttribute("data-turma"))===0)});
  var sel=$('[data-k="a.l1"],[data-k="a.l2"],[data-k="a.l3"]'),usados=sel.map(function(s){return s.value});
  sel.forEach(function(s){$("option",s).forEach(function(o){o.disabled=!!o.value&&o.value!==s.value&&usados.indexOf(o.value)>=0})});
  $("[data-depende]").forEach(function(c){var d=document.querySelector('[data-k="'+c.getAttribute("data-depende")+'"]');c.hidden=!(d&&d.value)});
}
document.addEventListener("change",atualizar);document.addEventListener("input",atualizar);
document.addEventListener("vigovgt:carregado",atualizar,true);
var _a=window.WB_atualizar;window.WB_atualizar=function(){if(_a)_a();atualizar()};
atualizar();setTimeout(atualizar,1500);setTimeout(atualizar,4000);
})();
