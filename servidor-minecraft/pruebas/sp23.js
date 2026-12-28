var out=[]; function t(n,ok,x){out.push((ok?'OK   ':'FALLA ')+n+(ok?'':'  -> '+x))}
function avr(t0){for(var i=0;i<t0/20;i++){NOW+=1000;adv(20)}}
function dic(){return CMDS.filter(function(c){return c.indexOf('tellraw')==0&&/jugadores simulados|RESULTADO|Ensayo|ensayo/.test(c)}).map(function(c){return c.replace(/.*"text":"([^"]*)","color".*/,'$1')})}
PD['copixts_lobby']='2';PD['copixts_pregen']='iniciado';PD['copixts_borde']='5000'; jug('Copixts_By',{gm:'creative'}); H.loaded({server:server});
var FL={}; var rc=server.runCommandSilent; server.runCommandSilent=function(c){var m=c.match(/^forceload (add|remove) (\S+ \S+ \S+ \S+)$/); if(m){if(m[1]=='add')FL[m[2]]=1;else delete FL[m[2]]} return rc(c)};
adv(5); CMDS=[]; run(['evento','ensayo_carga']); var maxF=0,maxZ=0; for(var i=0;i<620;i++){avr(20);maxF=Math.max(maxF,Object.keys(FL).length);maxZ=Math.max(maxZ,ENT.length)}
var d=dic(); out=out.concat(d); t('50 zonas y 400 zombis en el pico',maxF==50&&maxZ==400,maxF+' '+maxZ); t('todo limpio al final',Object.keys(FL).length==0&&ENT.length==0&&!CARGA&&PD['copixts_carga']=='',Object.keys(FL).length+' '+ENT.length);
var z=Object.keys(cargaPuntos(server,50)); t('dentro del borde',cargaPuntos(server,100).every(function(p){return Math.abs(p[0])+80<=2500&&Math.abs(p[1])+80<=2500})&&cargaPuntos(server,100).length==100);
// lento: se corta
server.getAverageTickTime=function(){return Object.keys(FL).length>=20?100:40}; CMDS=[]; run(['evento','ensayo_carga','*'],{jugadores:50}); avr(8000); out=out.concat(dic().slice(-2)); t('se corta si no aguanta',Object.keys(FL).length==0&&!CARGA);
run(['evento','ensayo_carga']); avr(600); run(['evento','ensayo_carga','parar']); avr(800); t('parar limpia',Object.keys(FL).length==0&&ENT.length==0&&!CARGA,Object.keys(FL).length+' '+ENT.length);
run(['evento','ensayo_carga']); avr(600); CARGA=null; H.loaded({server:server}); avr(800); t('tras un apagón se limpia al arrancar',Object.keys(FL).length==0,Object.keys(FL).length);
out.concat(LOG.filter(function(l){return l.charAt(0)=='E'})).join('\n')
