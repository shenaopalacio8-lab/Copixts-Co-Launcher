function nodo(name){var n={name:name,kids:[],requires:function(){return n},executes:function(f){n.exec=f;return n},then:function(c){n.kids.push(c);return n}};return n}
var Cm={literal:function(x){return nodo(x)},argument:function(x){return nodo('<'+x+'>')}};
var mk=function(){return {create:function(){return 0},getResult:function(ctx,k){return ctx.args[k]}}};
var Ar={INTEGER:mk(),GREEDY_STRING:mk(),WORD:mk()};
var root; H.reg({commands:Cm,arguments:Ar,register:function(r){root=r}});
var SRC={server:server,getPlayer:function(){return {getGameProfile:function(){return {getName:function(){return 'Copixts_By'}}}}},withSuppressedOutput:function(){return SRC}};
function run(path,args){var n=root;for(var i=0;i<path.length;i++){var p=path[i];var f=null;for(var j=0;j<n.kids.length;j++){var k=n.kids[j]; if(k.name==p||(k.name.charAt(0)=='<'&&p=='*')){f=k;break}} if(!f) throw 'no '+p; n=f} return n.exec({source:SRC,args:args||{}})}
function adv(t){for(var i=0;i<t;i++){TICK++; var keep=[]; var due=[]; for(var q=0;q<Q.length;q++){ if(Q[q][0]<=TICK) due.push(Q[q]); else keep.push(Q[q]) } Q=keep; for(var d=0;d<due.length;d++) due[d][1]({}); H.tick({server:server})}}
H.loaded({server:server}); adv(120);
H.login({server:server,player:{getGameProfile:function(){return {getName:function(){return 'Copixts_By'}}}}}); adv(50);
var cmds=[['estado'],['ayuda'],['intro'],['intro_url','*'],['staff','*'],['volver'],['centro'],['oleadas','pausar'],['oleadas','reanudar'],['oleadas','cada','*'],['dia','*'],['oleada'],['lobby'],['reconstruir_lobby'],['iniciar_con_intro','*']];
var args={url:'https://x/y.mp4',jugador:'Pepe',minutos:30,numero:2,segundos_del_video:3};
for(var i=0;i<cmds.length;i++){ CMDS=[]; try{ run(cmds[i],args) }catch(e){LOG.push('X '+cmds[i]+': '+e)} }
adv(400); NOW+=3*86400000; adv(100);
LOG.filter(function(l){return l.charAt(0)!='I'||l.indexOf('Error')>=0}).join('\n')+'\n---\n'+LOG.slice(-6).join('\n')
