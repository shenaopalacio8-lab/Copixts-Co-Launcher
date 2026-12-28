S=/home/claude/copixts-co-launcher/servidor-minecraft/kubejs/server_scripts
python3 - <<'P'
s=open('sp22.js').read().split("\n")
b="\n".join(s[4:-2])
open('sp22t.js','w').write('\n'.join(s[:4])+"\ntry{\n"+b+"\n}catch(e){out.push('EXCEPCION '+e+' '+JSON.stringify(PD.copixts_d2)+LOG.slice(-6).join('|'))}\n"+s[-2] if s[-1]=='' else '')
P
(cat pre.js pre2.js pre3.js pre4.js pre5.js pre6.js; echo 'var NC=0;'; cat sim.js $S/copixts_ayuda.js $S/copixts_carga.js $S/copixts_dia2.js $S/copixts_evento.js $S/copixts_limite.js $S/copixts_senal.js $S/copixts_sin_infeccion.js cab.js sp22t.js) > f22.js
java -Dfile.encoding=UTF-8 -Dstdout.encoding=UTF-8 -cp .:rhino.jar:gson.jar:lang3.jar T f22.js 2>&1 | grep -v "JAVA" | cut -c1-900
