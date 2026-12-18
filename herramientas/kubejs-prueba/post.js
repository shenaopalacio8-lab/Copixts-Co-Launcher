function nodo(name){var n={name:name,kids:[],requires:function(){return n},executes:function(f){n.exec=f;return n},then:function(c){n.kids.push(c);return n}};return n}
var Cm={literal:function(x){return nodo(x)},argument:function(x){return nodo('<'+x+'>')}};
var mk=function(){return {create:function(){return 0},getResult:function(ctx,k){return ctx.args[k]}}};
var Ar={INTEGER:mk(),GREEDY_STRING:mk(),WORD:mk()};
var root; H.reg({commands:Cm,arguments:Ar,register:function(r){root=r}});
var SRC={server:server,getPlayer:function(){return {getGameProfile:function(){return {getName:function(){return 'Copixts_By'}}}}},withSuppressedOutput:function(){return SRC}};
function run(path,args){var n=root;for(var i=0;i<path.length;i++){var p=path[i];for(var j=0;j<n.kids.length;j++){var k=n.kids[j]; if(k.name==p||(k.name.charAt(0)=='<'&&p=='*')){n=k;break}}} return n.exec({source:SRC,args:args||{}})}
function adv(t){for(var i=0;i<t;i++){TICK++; var keep=[]; var due=[]; for(var q=0;q<Q.length;q++){ if(Q[q][0]<=TICK) due.push(Q[q]); else keep.push(Q[q]) } Q=keep; for(var d=0;d<due.length;d++) due[d][1]({}); H.tick({server:server})}}
H.loaded({server:server}); adv(120);
CMDS=[]; run(['logo']); var frames=CMDS.filter(function(c){return c.indexOf('summon')>0}); 
var ids=frames.map(function(c){return c.match(/map:(\d+)/)[1]}); var u={}; ids.forEach(function(x){u[x]=1});
LOG.push('logo marcos='+frames.length+' ids distintos='+Object.keys(u).length+' primero='+frames[0]+' ultimo='+frames[frames.length-1]);
CMDS=[]; run(['ir']); LOG.push('IR: '+CMDS.join(' || '));
CMDS=[]; run(['iniciar']); adv(260); LOG.push('INICIAR: '+CMDS.filter(function(c){return c.indexOf('title @a title')==0||c.indexOf('tp ')>=0||c.indexOf('spread')>=0}).join(' || '));
NOW+=89*60000+30000; adv(40); NOW+=40000; CMDS=[]; adv(40); LOG.push('OLEADA: '+CMDS.filter(function(c){return c.indexOf('positioned ~')>0||c.indexOf('hordes')==0}).slice(0,4).join(' || '));
LOG.join('\n')
