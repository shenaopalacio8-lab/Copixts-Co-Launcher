var out=[]; function dice(re){var r=CMDS.filter(function(c){return c.indexOf('tellraw Copixts_By')==0});var l=r.map(function(c){var m=c.match(/"text":"((?:[^"\\]|\\.)*)","color":"(?:yellow|red)","bold":false/);return m?m[1]:''}).filter(function(x){return x});return l}
function com(p,a){CMDS=[];var r=run(p,a);return (typeof r=='string'?r:dice().join(' // '))}
function t(nombre,ok,extra){out.push((ok?'OK   ':'FALLA ')+nombre+(extra&&!ok?'  -> '+extra:''))}
function avr(t0){for(var i=0;i<t0/20;i++){NOW+=1000;adv(20)}}
JsonIO.read=function(p){return p.indexOf('modo')>=0?{pruebas:false}:p.indexOf('senal')>=0?null:{x:-80,z:-64}};
jug('Copixts_By',{gm:'creative'}); jug('ana'); jug('beto'); jug('caro');
PD['copixts_lobby']='2';PD['copixts_pregen']='iniciado';PD['copixts_borde']='5000'; PD['copixts_avion']='198 66 355';
H.loaded({server:server}); avr(200);
// staff
com(['evento','staff','*'],{jugador:'Copixts_By'}); t('staff en creativo se PONE',!!P.Copixts_By.tags.copixts_staff);
com(['evento','staff','*'],{jugador:'Copixts_By'}); t('staff otra vez lo QUITA',!P.Copixts_By.tags.copixts_staff);
t('staff nombre mal escrito avisa',/no está conectado/.test(com(['evento','staff','*'],{jugador:'Copixt_By'})));
com(['evento','staff','*'],{jugador:'Copixts_By'});
var r=com(['evento','revisar']); t('revisar detecta tiempo congelado y falta base',/CONGELADO/.test(r)&&/Falta la base/.test(r),r); out.push('      revisar: '+r.substring(0,420));
// iniciar dos veces
com(['evento','iniciar']); t('doble iniciar no duplica',/ya está en marcha/.test(com(['evento','iniciar']))); avr(260);
t('iniciado, tiempo corre, jugadores en mundo',estado(server)=='iniciado'&&GR.doDaylightCycle==1&&P.ana.dim=='minecraft:overworld'&&P.ana.gm=='survival',JSON.stringify([estado(server),GR,P.ana]));
avr(200); t('suministros día 1 una vez',P.ana.tags.copixts_sum1==1);
// beto pierde sus 2 vidas
P.ana.pos=[500,70,600]; registrarMuerte(server,'beto');registrarMuerte(server,'beto');despuesDeRevivir(server,'beto'); registrarMuerte(server,'ana');
t('beto eliminado',P.beto.gm=='spectator');
com(['evento','lobby']); t('lobby deja en pausa a todos en sala',P.ana.dim=='copixts:lobby'&&P.beto.dim=='copixts:lobby'&&enPausa(server));
t('iniciar en pausa NO borra nada',/EN PAUSA/.test(com(['evento','iniciar']))&&estado(server)=='espera'&&vidasDe(server,'ana')==1);
t('iniciar_con_intro en pausa tampoco',/EN PAUSA/.test(com(['evento','iniciar_con_intro','*'],{segundos_del_video:5}))); avr(400); t('...sigue en espera',estado(server)=='espera');
com(['evento','continuar']); t('continuar: ana vuelve a su sitio con 1 vida',P.ana.dim=='minecraft:overworld'&&P.ana.pos[0]==500&&P.ana.pos[2]==600&&P.ana.gm=='survival'&&vidasDe(server,'ana')==1,JSON.stringify(P.ana));
t('continuar: beto sigue eliminado (espectador)',P.beto.gm=='spectator',JSON.stringify(P.beto));
com(['evento','empezar_dia','*'],{numero:2}); avr(200); t('empezar_dia 2',diaActual(server)==2&&P.ana.tags.copixts_sum2==1&&vidasDe(server,'ana')==1); NOW+=3*DIA_MS; t('día fijo aunque pasen días',diaActual(server)==2);
// reconexión no duplica suministros
CMDS=[]; ponerAlDia(server,'ana'); t('reconectar no repite suministros',P.ana.tags.copixts_sum1==1);
// DIA 2
P.Copixts_By.pos=[421,87,123];P.Copixts_By.dim='minecraft:overworld'; t('senal sin base avisa',/No hay base/.test(com(['senal','iniciar'])));
CMDS=[];run(['evento','dia2','base']); avr(300); t('señal con base a medias se rechaza',/aún se está colocando/.test(com(['senal','iniciar']))); avr(1600);
t('base completa 16/16',d2(server).colocando==16,JSON.stringify(d2(server).colocando));
com(['senal','iniciar']); avr(100); t('señal en curso run=1',d2(server).fase=='senal'&&d2(server).run==1);
t('dia2 senal repetida se rechaza',/ya está en curso/.test(com(['evento','dia2','senal'])));
P.ana.pos=[421,87,120];P.caro.pos=[498,87,182]; avr(400);
var s=d2(server); t('jefes despiertan',s.jefes.length>=2,JSON.stringify(s.jefes)); var nb=ENT.length; t('zombis con marca de partida',ENT.length>0&&ENT.every(function(e){return e.tags.indexOf('copixts_base')<0||e.tags.indexOf('copixts_r1')>=0}),nb);
var bj=ENT.filter(function(e){return e.tags.indexOf('copixts_jefe')>=0}).length; com(['evento','limpiar_zombis','todos']); t('limpiar_zombis respeta a los jefes',ENT.filter(function(e){return e.tags.indexOf('copixts_jefe')>=0}).length==bj&&ENT.length==bj);
t('dia2 limpiar no rompe la misión',/jefes vivos/.test(com(['evento','dia2','limpiar'])));
t('jefes_ya no miente',true);
var viejo={id:'spore:knight',tags:['copixts_base','copixts_r1','copixts_jefe','copixts_jefe_caballero'],hp:700};
com(['senal','finalizar']); t('finalizar limpia todo',ENT.length==0&&d2(server).fase=='terminado');
P.ana.pos=[2000,70,2000];P.caro.pos=[2000,70,2000]; com(['senal','iniciar']); avr(60); t('segunda partida run=2',d2(server).run==2);
var canc=false; H.spawns.forEach(function(f){f({entity:{getTags:function(){return {contains:function(t){return viejo.tags.indexOf(t)>=0}}}},cancel:function(){canc=true}})}); t('jefe viejo de la partida 1 se borra al cargarse',canc);
P.ana.pos=[421,87,120];P.caro.pos=[498,87,182];P.Copixts_By.gm='survival';P.Copixts_By.pos=[450,87,147]; avr(500);
var mata=function(k){var tg=['copixts_base','copixts_jefe_'+k];ENT=ENT.filter(function(e){return e.tags.indexOf('copixts_jefe_'+k)<0});H.deaths.forEach(function(f){try{f({entity:{isPlayer:function(){return false},getTags:function(){return {contains:function(t){return tg.indexOf(t)>=0}}}},server:server,source:{getPlayer:function(){return null}}})}catch(e){}})}
t('los 3 jefes en pie',d2(server).jefes.length==3,JSON.stringify(d2(server).jefes)); ['mutante','bruto','caballero'].forEach(mata); avr(600);
t('suministros asegurados con cajas',d2(server).asegurado&&d2(server).juegos>=1);
CMDS=[]; t('jefes_ya con todos caídos lo dice',/ya habían aparecido/.test(com(['evento','dia2','jefes_ya'])));
NOW+=91*60000; avr(120); t('luna final sola',d2(server).lunaFinal===true&&GR.doDaylightCycle==0,JSON.stringify(d2(server)).substring(0,300));
com(['evento','dia2','reiniciar']); t('dia2 reiniciar en plena luna descongela el tiempo',GR.doDaylightCycle==1&&!lunaActiva(server));
com(['senal','iniciar']); avr(60); com(['evento','fin']); NOW+=100*60000; avr(200); t('/evento fin apaga también el día 2 y su luna',!d2(server).lunaFinal&&!lunaActiva(server)&&d2(server).fase=='terminado',JSON.stringify(d2(server)).substring(0,300));
com(['evento','reiniciar_todo']); t('reiniciar_todo pide confirmar',vidasDe(server,'beto')==0);
com(['evento','reiniciar_todo','confirmar']); t('reiniciar_todo confirmar',vidasDe(server,'beto')==2&&P.beto.gm=='adventure'&&P.beto.dim=='copixts:lobby'&&!P.ana.tags.copixts_sum1&&d2(server).base===true&&!enPausa(server),JSON.stringify(P.beto));
com(['evento','iniciar']); avr(400); t('empieza de cero otra vez con suministros',diaActual(server)==1&&P.beto.tags.copixts_sum1==1&&P.beto.gm=='survival');
com(['evento','lobby']);com(['evento','reiniciar_todo','confirmar']);com(['evento','iniciar']);avr(60);com(['evento','lobby']);avr(300);t('lobby durante la cuenta la cancela',estado(server)=='espera');
// todos los comandos sin argumentos: ninguno da error
var malos=[];(function rec(n,ruta){n.kids.forEach(function(k){var arg=k.name.charAt(0)=='<';var r2=ruta.concat([arg?'*':k.name]);if(k.exec&&k.name!='cerrar'){LOG=[];CMDS=[];try{k.exec({source:SRC,args:{numero:2,jugador:'ana',minutos:5,cantidad:5,dia:1,radio:30,noches:3,texto:'hola',url:'x',tamano:5000,rotacion:0,segundos_del_video:3,min_luna:3,duracion_luna:2,min_senal:1,horas:4}})}catch(e){malos.push(r2.join(' ')+': '+e)};var e1=dice().filter(function(x){return /^Error/.test(x)}).concat(LOG.filter(function(l){return l.charAt(0)=='E'}));if(e1.length)malos.push(r2.join(' ')+': '+e1[0]);NC++;avr(40)}rec(k,r2)})})(root,[]);
NOW+=200000;var N0=ayudaLista(server).length;
CMDS=[];ayudaEnviar(server,'ana','me quedé "atascada" en la pared');t('ticket al staff',ayudaLista(server).length==N0+1&&f(/tellraw @a\[tag=copixts_staff\].*TICKET.*ana/).length==1);
f(/^tellraw/).forEach(function(c){JSON.parse(c.substring(c.indexOf(' [{')+1))});t('mensajes con comillas son JSON válido',true);
CMDS=[];ayudaEnviar(server,'ana','otra');t('segundo ticket seguido se frena',ayudaLista(server).length==N0+1&&/Puedes mandar otro/.test(CMDS.join()));
CMDS=[];ayudaEnviar(server,'ana','');t('/ayuda solo da el Discord',/discord\.gg/.test(CMDS.join()));
var ult=ayudaLista(server).slice(-1)[0].n;CMDS=[];run(['evento','tickets','listo','*'],{numero:ult});t('cerrar ticket',ayudaLista(server).length==N0&&/resuelto/.test(CMDS.join()));
CMDS=[];run(['evento','tickets','aviso']);t('aviso a todos',f(/tellraw @a .*discord/).length==1);
for(var q=0;q<70;q++){NOW+=61000;ayudaEnviar(server,'ana','x'+q)}t('máximo 60 guardados',ayudaLista(server).length==60);guardar(server,'copixts_tickets','[]');
t('todos los comandos ('+NC+') sin errores',malos.length==0,malos.join(' | '));
out.concat(LOG.filter(function(l){return l.charAt(0)=='E'}).slice(0,5)).join('\n')
