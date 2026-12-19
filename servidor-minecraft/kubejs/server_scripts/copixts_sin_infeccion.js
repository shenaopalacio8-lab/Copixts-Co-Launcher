// Copixts - sin infección de The Hordes en jugadores (19/12/2026)
// La infección (efecto hordes:infected) mataba a los jugadores por pura suerte.
// config\hordes-common.toml ya tiene infectPlayers = false; esto además quita el efecto
// a quien lo tenga (por si alguien ya estaba infectado o la config no se recargó).
ServerEvents.tick(e => {
  var server = e.server
  if (Number(server.getTickCount()) % 100 != 0) return
  server.runCommandSilent('effect clear @a hordes:infected')
})
