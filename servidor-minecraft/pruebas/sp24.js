// el reloj del mundo (gametime) se para sin jugadores, como con The Hordes pauseEventServer=true
var PARADO=false, GT=1000; var _r24=server.runCommandSilent; server.runCommandSilent=function(c){ if(c=='time query gametime'){return GT} return _r24(c)};
server.scheduleInTicks=function(t,f){Q.push([GT+t,f])};
adv=function(t){for(var i=0;i<t;i++){TICK++; if(!PARADO)GT++; var keep=[],due=[]; for(var q=0;q<Q.length;q++){ if(Q[q][0]<=GT) due.push(Q[q]); else keep.push(Q[q]) } Q=keep; for(var d=0;d<due.length;d++) due[d][1]({}); H.tick({server:server})}};
