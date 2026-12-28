H.ticks=[];H.deaths=[];H.regs=[];
ServerEvents.tick=function(f){H.ticks.push(f)}; ServerEvents.commandRegistry=function(f){H.regs.push(f)};
EntityEvents.death=function(f){H.deaths.push(f)};
