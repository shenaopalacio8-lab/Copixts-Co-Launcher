// =====================================================================================
//  Copixts Co. - AYUDA Y TICKETS   (28/12/2026)
//  Jugadores (sin ser OP):
//    /ayuda             enlace al Discord para abrir un ticket
//    /ayuda <mensaje>   avisa AL MOMENTO al staff conectado (con nombre, sitio y botón de TP) y queda guardado
//  Staff:
//    /evento tickets                 pendientes    | /evento tickets listo <numero>   lo cierra y avisa al jugador
//    /evento tickets aviso           manda ya a todos el aviso del Discord
//  Aviso automático del Discord: al entrar y cada 30 minutos.
// =====================================================================================
var AYUDA_DISCORD = 'https://discord.gg/kaXSKQ5ZnJ'
var AYUDA_CADA_MIN = 30          // cada cuántos minutos sale el aviso (0 = nunca)
var AYUDA_ESPERA_SEG = 60        // un jugador no puede mandar otro mensaje antes de esto
var ayudaUltimo = {}

function ayudaCrudo(server, sel, partes) { cmd(server, 'tellraw ' + sel + ' ' + JSON.stringify([{ text: '[Copixts Co.] ', color: 'gold', bold: true }].concat(partes))) }
function ayudaEnlace(server, sel, texto) {
  ayudaCrudo(server, sel, [{ text: texto + ' ', color: 'white', bold: false },
    { text: '[ABRIR DISCORD]', color: 'aqua', bold: true, underlined: true, clickEvent: { action: 'open_url', value: AYUDA_DISCORD }, hoverEvent: { action: 'show_text', contents: AYUDA_DISCORD } }])
}
function ayudaLista(server) { try { return JSON.parse(leer(server, 'copixts_tickets', '[]')) || [] } catch (e) { return [] } }
function ayudaAvisoTodos(server) { ayudaEnlace(server, '@a', '\u00bfTienes un problema? Abre un ticket en nuestro Discord, o escribe /ayuda y lo que te pasa.') }

function ayudaEnviar(server, n, texto) {
  texto = String(texto).replace(/[\u00a7\r\n]/g, ' ').trim().substring(0, 160)
  if (!texto) { ayudaEnlace(server, n, 'Abre un ticket en nuestro Discord:'); return }
  var ahora = Date.now(), falta = Math.ceil(((ayudaUltimo[n] || 0) + AYUDA_ESPERA_SEG * 1000 - ahora) / 1000)
  if (falta > 0) { msg(server, n, 'Ya le lleg\u00f3 tu mensaje al staff. Puedes mandar otro en ' + falta + ' segundos.', 'yellow'); return }
  ayudaUltimo[n] = ahora
  var num_ = num(server, 'copixts_ticket_n', 0) + 1, p = posicionDe(server, n)
  guardar(server, 'copixts_ticket_n', num_)
  var l = ayudaLista(server); l.push({ n: num_, j: n, t: texto, p: p, d: diaActual(server) })
  while (l.length > 60) l.shift()                                 // no crece sin fin
  guardar(server, 'copixts_tickets', JSON.stringify(l))
  var sitio = enLobby(server, n) ? 'sala de espera' : p.join(' ')
  console.info('[Copixts] TICKET ' + num_ + ' de ' + n + ' (' + sitio + '): ' + texto)
  ayudaCrudo(server, '@a[tag=copixts_staff]', [{ text: 'TICKET ' + num_ + ' ', color: 'red', bold: true }, { text: n + ' (' + sitio + '): ', color: 'yellow', bold: false }, { text: texto + ' ', color: 'white', bold: false },
    { text: '[IR] ', color: 'aqua', bold: true, clickEvent: { action: 'suggest_command', value: '/tp ' + n } },
    { text: '[LISTO]', color: 'green', bold: true, clickEvent: { action: 'suggest_command', value: '/evento tickets listo ' + num_ } }])
  cmd(server, 'execute as @a[tag=copixts_staff] at @s run playsound minecraft:block.note_block.pling master @s ~ ~ ~ 1 1.5')
  var hay = cmd(server, 'execute if entity @a[tag=copixts_staff]') > 0
  ayudaEnlace(server, n, 'Tu ticket es el n\u00famero ' + num_ + (hay ? ' y ya le lleg\u00f3 al staff.' : ', pero ahora no hay staff dentro del juego.') + ' Si es urgente o quieres mandar una captura:')
}

ServerEvents.tick(event => {
  var t = Number(event.server.getTickCount())
  if (AYUDA_CADA_MIN > 0 && t % (AYUDA_CADA_MIN * 1200) == 0) ayudaAvisoTodos(event.server)
})
PlayerEvents.loggedIn(event => {
  var server = event.server, n = String(event.player.getGameProfile().getName())
  server.scheduleInTicks(300, () => ayudaEnlace(server, n, '\u00bfNecesitas ayuda? Abre un ticket en nuestro Discord, o escribe /ayuda y lo que te pasa.'))
})

ServerEvents.commandRegistry(event => {
  var Commands = event.commands, Arguments = event.arguments
  var ok4 = (ctx, f) => { try { f(ctx.source.server) } catch (e) { responder(ctx, 'Error: ' + e) } return 1 }
  var pedir = (ctx, s, texto) => {
    var n = quien(ctx)
    if (n) ayudaEnviar(s, n, texto); else console.info('[Copixts] /ayuda es para jugadores. Pendientes: /evento tickets')
  }
  event.register(Commands.literal('ayuda').executes(ctx => ok4(ctx, s => pedir(ctx, s, '')))
    .then(Commands.argument('mensaje', Arguments.GREEDY_STRING.create(event)).executes(ctx => ok4(ctx, s => pedir(ctx, s, Arguments.GREEDY_STRING.getResult(ctx, 'mensaje'))))))
  event.register(Commands.literal('evento').requires(s => s.hasPermission(2))
    .then(Commands.literal('tickets').executes(ctx => ok4(ctx, s => {
      var l = ayudaLista(s)
      responder(ctx, l.length ? 'Tickets pendientes: ' + l.length : 'No hay tickets pendientes.')
      l.slice(-10).forEach(x => responder(ctx, x.n + ') ' + x.j + ' [' + x.p.join(' ') + ', d\u00eda ' + x.d + ']: ' + x.t))
    }))
      .then(Commands.literal('aviso').executes(ctx => ok4(ctx, s => { ayudaAvisoTodos(s); responder(ctx, 'Aviso del Discord enviado a todos.') })))
      .then(Commands.literal('listo').then(Commands.argument('numero', Arguments.INTEGER.create(event)).executes(ctx => ok4(ctx, s => {
        var k = Arguments.INTEGER.getResult(ctx, 'numero'), l = ayudaLista(s), x = l.filter(q => q.n == k)[0]
        if (!x) { responder(ctx, 'No hay ning\u00fan ticket pendiente con el n\u00famero ' + k + '.'); return }
        guardar(s, 'copixts_tickets', JSON.stringify(l.filter(q => q.n != k)))
        msg(s, x.j, 'El staff marc\u00f3 como resuelto tu ticket ' + k + '. Si sigue el problema, escribe /ayuda otra vez.', 'green')
        responder(ctx, 'Ticket ' + k + ' de ' + x.j + ' cerrado.')
      }))))))
})
