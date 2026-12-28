var HORA=1000, DIA=5, PAINTS=[];
var _rc=server.runCommandSilent;
server.runCommandSilent=function(c){ if(c=='time query daytime') {CMDS.push(c);return HORA} if(c=='time query day'){CMDS.push(c);return DIA} if(c.indexOf('time set ')==0){HORA=Number(c.split(' ')[2])} return _rc(c)};
server.getAverageTickTime=function(){return 38.5};
server.getScoreboard=function(){return {getObjective:function(){return {}},getOrCreatePlayerScore:function(k){return {getScore:function(){return k=='#x'?120:k=='#y'?64:-40}}}}};
server.getPlayerList=function(){return {getPlayers:function(){return {size:function(){return PLAYERS.length},get:function(i){return {latency:42,getTags:function(){return {contains:function(t){return false}}},paint:function(o){PAINTS.push(JSON.stringify(o))},getGameProfile:function(){return {getName:function(){return PLAYERS[i]}}}}}}}}};
