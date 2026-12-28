H.loadeds=[]; ServerEvents.loaded=function(f){H.loadeds.push(f)}; H.loaded=function(e){for(var i=0;i<H.loadeds.length;i++)H.loadeds[i](e)};
H.spawns=[]; EntityEvents.spawned=function(f){H.spawns.push(f)};
var JW=null; JsonIO.write=function(p,o){JW=[p,o]}; var _jr=JsonIO.read; JsonIO.read=function(p){ if(p.indexOf('senal')>=0) return JCFG; return _jr(p)}; var JCFG=null;
