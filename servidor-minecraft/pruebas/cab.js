H.tick=function(e){for(var i=0;i<H.ticks.length;i++)H.ticks[i](e)};
function nodo(name){var n={name:name,kids:[],requires:function(){return n},executes:function(f){n.exec=f;return n},then:function(c){n.kids.push(c);return n}};return n}
var Cm={literal:function(x){return nodo(x)},argument:function(x){return nodo('<'+x+'>')}};
var mk=function(){return {create:function(){return 0},getResult:function(ctx,k){return ctx.args[k]}}};
var Ar={INTEGER:mk(),GREEDY_STRING:mk(),WORD:mk()};
var root=nodo('');
for(var r=0;r<H.regs.length;r++) H.regs[r]({commands:Cm,arguments:Ar,register:function(x){ var ya=root.kids.filter(function(k){return k.name==x.name})[0]; if(!ya) root.kids.push(x); else { for(var i=0;i<x.kids.length;i++) ya.kids.push(x.kids[i]); if(x.exec) ya.exec=x.exec } }});
var SRC={server:server,hasPermission:function(){return true},getPlayer:function(){return {getGameProfile:function(){return {getName:function(){return 'Copixts_By'}}}}},withSuppressedOutput:function(){return SRC}};
function run(path,args){var n=root;for(var i=0;i<path.length;i++){var p=path[i];var f=false;for(var j=0;j<n.kids.length;j++){var k=n.kids[j]; if(k.name==p||(k.name.charAt(0)=='<'&&p=='*')){n=k;f=true;break}} if(!f) return 'NO RUTA '+path.join(' ')} return n.exec({source:SRC,args:args||{}})}
function adv(t){for(var i=0;i<t;i++){TICK++; var keep=[]; var due=[]; for(var q=0;q<Q.length;q++){ if(Q[q][0]<=TICK) due.push(Q[q]); else keep.push(Q[q]) } Q=keep; for(var d=0;d<due.length;d++) due[d][1]({}); H.tick({server:server})}}
function f(re){return CMDS.filter(function(c){return re.test(c)})}
