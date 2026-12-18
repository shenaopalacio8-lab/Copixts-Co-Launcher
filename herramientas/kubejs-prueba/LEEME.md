# Probar copixts_evento.js con el mismo Rhino del servidor

Necesita (copiar del servidor): `mods/rhino-forge-2001.2.3-build.10.jar` como rhino.jar,
`libraries/.../gson-2.10.1.jar` como gson.jar y `libraries/.../commons-lang3-3.12.0.jar` como lang3.jar.

    javac -cp rhino.jar T.java
    cat pre.js ../../servidor-minecraft/kubejs/server_scripts/copixts_evento.js post.js > full.js
    java -cp rhino.jar:gson.jar:lang3.jar:. T full.js

pre.js simula el servidor (comandos, jugadores, datos guardados); post.js / post2.js ejecutan los comandos /evento.
Fallos de este Rhino encontrados así: const/let en bucles se quedan con el primer valor, const en try da
"redeclaration of var", Math.PI no existe.
