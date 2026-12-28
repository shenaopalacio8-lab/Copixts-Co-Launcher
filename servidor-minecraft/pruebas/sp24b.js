PD['copixts_carga_restos']='si'; PARADO=true; CMDS=[]; LOG=[]; run(['evento','ensayo_carga']); avr(200);
t('mundo parado: avisa y cancela', LOG.join().indexOf('NO SE PUEDE MEDIR')>=0&&!CARGA, LOG.join('|')); 
avr(3000); t('vigilante avisa una vez', LOG.filter(function(l){return l.indexOf('OJO: el mundo')>=0}).length==1, LOG.length);
PARADO=false; LOG=[]; avr(100); run(['evento','ensayo_carga']); avr(200); t('despues arranca bien', !!CARGA&&CARGA.vivo&&Object.keys(FL).length>0); run(['evento','ensayo_carga','parar']); avr(1200); t('y limpia', !CARGA&&Object.keys(FL).length==0);
PD['copixts_carga_restos']=''; FL['-80 -80 80 80']=1; FL['112 -80 272 80']=1; H.loaded({server:server}); avr(1200); t('suelta restos viejos', Object.keys(FL).length==0&&PD['copixts_carga_restos']=='si', Object.keys(FL).join());
LOG.filter(function(l){return /Cargando|soltado/.test(l)}).slice(0,3).forEach(function(l){out.push(l)});
out.concat(LOG.filter(function(l){return l.charAt(0)=='E'})).join('\n')
