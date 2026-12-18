var H={}; var LOG=[]; var Q=[]; var TICK=0; var NOW=1797578000000;
var console={info:function(m){LOG.push('I '+m)},warn:function(m){LOG.push('W '+m)},error:function(m){LOG.push('E '+m)}};
Date.now=function(){return NOW};
var ServerEvents={tick:function(f){H.tick=f},loaded:function(f){H.loaded=f},commandRegistry:function(f){H.reg=f}};
var PlayerEvents={loggedIn:function(f){H.login=f}};
var JsonIO={read:function(p){return {x:-80,z:-64}}};
var PD={}; var CMDS=[];
var PLAYERS=['Copixts_By'];
var server={persistentData:{contains:function(k){return PD[k]!==undefined},getString:function(k){return PD[k]||''},putString:function(k,v){PD[k]=v}},
 runCommandSilent:function(c){CMDS.push(c); if(c.indexOf('tag=copixts_staff]')>0&&c.indexOf('execute if entity @a[name=')==0) return 0; if(c.indexOf('gamemode=!survival,gamemode=!adventure')>0) return 0; if(c.indexOf('if dimension copixts:lobby')>0) return 1; return 1},
 scheduleInTicks:function(t,f){Q.push([TICK+t,f])}, getPlayerList:function(){return {getPlayers:function(){return {size:function(){return PLAYERS.length},get:function(i){return {getGameProfile:function(){return {getName:function(){return PLAYERS[i]}}}}}}}}},
 getTickCount:function(){return TICK}, getCommands:function(){return {performPrefixedCommand:function(src,c){CMDS.push('[@s] '+c); return 1}}}};
