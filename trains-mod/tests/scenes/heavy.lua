-- The heavy-haul diesel wagon between a locomotive and a cargo wagon: python tools/modkit.py look heavy
-- The camera follows it. Commands: /stop, /slow, /go, /normal, /fast, /night, /day.
local loop = require("__entity-art-trains__/loop")

return function(s)
  local surface, force, player = s.surface, s.player.force, s.player
  loop.lay(surface, force, -21, -15, loop.LONG)
  surface.request_to_generate_chunks({ 0, 30 }, 4)
  surface.force_generate_chunk_requests()
  force.chart(surface, { { -130, -100 }, { 130, 160 } })
  player.set_controller({ type = defines.controllers.spectator })
  local cars = { surface.create_entity({ name = "locomotive", position = { 13, -15 }, direction = defines.direction.east, force = force }) }
  cars[2] = loop.couple(surface, force, "entity-art-heavy-haul-wagon", cars[1], 12)
  cars[3] = loop.couple(surface, force, "cargo-wagon", cars[2], 12)
  assert(#cars[1].train.carriages == 3, "the cars aren't coupled")

  local speed = 1.2
  local function light(dark)
    surface.always_day = not dark
    surface.freeze_daytime = true
    surface.daytime = dark and 0.5 or 0
  end
  for name, run in pairs({
    stop = function() speed = 0 end, slow = function() speed = 0.04 end, go = function() speed = 0.08 end,
    normal = function() speed = 0.5 end, fast = function() speed = 1.2 end,   -- 108 and 259 km/h, the locomotive's top speed
    night = function() light(true) end, day = function() light(false) end,
  }) do
    commands.remove_command(name)                       -- another scene may have it
    commands.add_command(name, "For looking at the train", run)
  end

  helpers.remove_path("entity-art-heavy")                -- or old pictures pass for new ones
  local start, shots = game.tick, 0
  script.on_nth_tick(1, function(e)                     -- not on_tick: the hidden test runner needs that one
    if not (cars[1].valid and cars[2].valid) then return end
    player.teleport(cars[2].position)
    cars[1].train.speed = speed
    -- Pictures as it goes round, in script-output/entity-art-heavy.
    local since = e.tick - start
    if since >= 60 and since % 150 == 0 and shots < 16 then
      shots = shots + 1
      game.take_screenshot({ surface = surface, position = cars[2].position, resolution = { 1500, 1400 }, zoom = 1.75,
        path = ("entity-art-heavy/%02d.png"):format(shots), show_entity_info = false, show_gui = false, force_render = true })
    end
    if since == 180 then player.print("Type /stop, /slow, /go, /normal, /fast, /night or /day. Close the game when you've seen enough.") end
  end)
end
