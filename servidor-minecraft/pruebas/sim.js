JsonIO.read=function(p){return p.indexOf("modo")>=0?{pruebas:false}:p.indexOf("senal")>=0?null:{x:-80,z:-64}};
// simulador con estado: etiquetas, modos de juego, dimensión, posición, gamerules y entidades de la base
var P={}; function jug(n,o){P[n]={tags:{},gm:'adventure',dim:'copixts:lobby',pos:[0,62,0]}; for(var k in (o||{}))P[n][k]=o[k]; PLAYERS=Object.keys(P)}
var GR={doDaylightCycle:0}, SCORE={}, ENT=[], BLOQ={};
function sel(s,self){ if(s=='@s')return self?[self]:[]; if(P[s])return [s]; if(s.indexOf('@a')!=0)return [];
 var m=s.match(/\[(.*)\]/), c=m?m[1].split(','):[]; return Object.keys(P).filter(function(n){var p=P[n]; return c.every(function(x){var kv=x.split('='),k=kv[0],v=kv.slice(1).join('='),neg=v.charAt(0)=='!'; if(neg)v=v.substring(1); var r=true;
  if(k=='name')r=n==v; else if(k=='tag')r=!!p.tags[v]; else if(k=='gamemode')r=p.gm==v; else return true; return neg?!r:r})})}
server.runCommandSilent=function(c){CMDS.push(c); return ej(c,null)};
function entsel(s){var c=s.replace(/^@e\[?|\]$/g,'').split(','); return ENT.filter(function(e){return c.every(function(x){var kv=x.split('='),v=kv[1]||'',neg=v.charAt(0)=='!'; if(kv[0]!='tag')return true; if(neg)v=v.substring(1); var r=e.tags.indexOf(v)>=0; return neg?!r:r})})}
function ej(c,self){ var m;
 if((m=c.match(/^execute in minecraft:overworld run ((?!tp ).*)$/))) return ej(m[1],self);
 if(m=c.match(/^tag (\S+) (add|remove) (\S+)$/)){ if(m[1].indexOf('@e')==0){var es=entsel(m[1]);es.forEach(function(e){var i=e.tags.indexOf(m[3]); if(m[2]=='add'){if(i<0)e.tags.push(m[3])}else if(i>=0)e.tags.splice(i,1)});return es.length}
   var k=0; sel(m[1],self).forEach(function(n){var t=P[n].tags; if(m[2]=='add'){if(!t[m[3]]){t[m[3]]=1;k++}}else if(t[m[3]]){delete t[m[3]];k++}});return k}
 if(m=c.match(/^gamemode (\S+) (\S+)$/)){var l=sel(m[2],self);l.forEach(function(n){P[n].gm=m[1]});return l.length}
 if(m=c.match(/^execute if entity (@a\S*)$/)) return sel(m[1]).length;
 if(m=c.match(/^execute if entity (@e\S*)$/)) return entsel(m[1]).length;
 if(m=c.match(/^execute as (\S+) at @s if dimension (\S+?)(?: if entity (@s\[.*\]))?( run .*)?$/)){var n=m[1]; if(!P[n]||P[n].dim!=m[2])return 0; if(m[3]&&sel(m[3].replace('@s','@a')).indexOf(n)<0)return 0; return 1}
 if(m=c.match(/^gamerule (\S+)(?: (\S+))?$/)){if(m[2]!=null)GR[m[1]]=m[2]=='true'?1:0;return GR[m[1]]||0}
 if(m=c.match(/^execute in (\S+) run tp (\S+) (\S+) (\S+) (\S+)/)){var l=sel(m[2],self);l.forEach(function(n){P[n].dim=m[1];P[n].pos=[Math.floor(+m[3]),Math.floor(+m[4]),Math.floor(+m[5])]});return l.length}
 if(m=c.match(/result score (\S+) copixts_pos run data get entity (\S+) Pos\[(\d)\]/)){if(P[m[2]]){SCORE[m[1]]=P[m[2]].pos[+m[3]];return 1}return 0}
 if(m=c.match(/result score (\S+) copixts_pos run data get entity (@e\S+) Health/)){var es=entsel(m[2]);if(!es.length)return 0;SCORE[m[1]]=es[0].hp;return 1}
 if(m=c.match(/run summon (\S+) .*Tags:\[([^\]]*)\]/)||c.match(/^summon (\S+) .*Tags:\[([^\]]*)\]/)){ if(m[1]=='minecraft:marker')return 1; var e={id:m[1],tags:m[2].replace(/"/g,'').split(','),hp:500};
   var canc=false; H.spawns.forEach(function(f){ f({entity:{getTags:function(){return {contains:function(t){return e.tags.indexOf(t)>=0}}}},cancel:function(){canc=true}})}); if(canc)return 0; ENT.push(e);return 1}
 if(m=c.match(/^execute in minecraft:overworld as (@e\S+) at @s run tp @s ~ ~-500 ~$/)){var es=entsel(m[1]);ENT=ENT.filter(function(e){return es.indexOf(e)<0});return es.length}
 if(m=c.match(/positioned (\S+) \S+ (\S+) if entity @a\[(.*)distance=\.\.(\d+)\]$/)){var f=m[3].replace(/,$/,'');return sel('@a['+f+']').filter(function(n){var p=P[n];return p.dim=='minecraft:overworld'&&Math.sqrt(Math.pow(p.pos[0]-m[1],2)+Math.pow(p.pos[2]-m[2],2))<=+m[4]}).length}
 if(m=c.match(/^execute in minecraft:overworld run (.*)$/)) return ej(m[1],self);
 if(c=='time query daytime')return HORA; if(c=='time query day')return DIA; if(m=c.match(/^time set (\d+)/)){HORA=+m[1];return 1}
 return 1 }
server.getCommands=function(){return {performPrefixedCommand:function(src,c){CMDS.push('[@s] '+c);return ej(c.split('@s').join('Copixts_By'),null)}}};
server.getScoreboard=function(){return {getObjective:function(){return {}},getOrCreatePlayerScore:function(k){return {getScore:function(){return SCORE[k]||0}}}}};
var Java={loadClass:function(){return {}}};
