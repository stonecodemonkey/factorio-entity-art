-- Our two wagons in a train, and a train of the game's own to compare: python tools/modkit.py look train
-- Commands: /stop, /go, /fast, /slow, /night, /day. Press Enter beside a locomotive to drive it yourself.
local loop = require("__entity-art-trains__/loop")
local ROBOPORT, GENERATOR = "entity-art-roboport-wagon", "entity-art-generator-wagon"

return function(s)
  local surface, force, player = s.surface, s.player.force, s.player
  loop.lay(surface, force, -21, -15)
  local trains = {
    loop.train(surface, force, 17, -15, { "locomotive", ROBOPORT, GENERATOR, ROBOPORT }),
    loop.train(surface, force, -9, 17, { "locomotive", "cargo-wagon", "cargo-wagon", "cargo-wagon" }, defines.direction.west),
  }
  for _, cars in ipairs(trains) do
    assert(#cars[1].train.carriages == #cars, "the cars aren't coupled")
    cars[1].insert({ name = "rocket-fuel", count = 10 })
  end
  for item, count in pairs({ rail = 200, locomotive = 2, ["cargo-wagon"] = 2, [ROBOPORT] = 5, [GENERATOR] = 5, ["rocket-fuel"] = 20 }) do
    player.insert({ name = item, count = count })
  end

  local speed = 0.04
  local function light(dark)
    surface.always_day = not dark
    surface.freeze_daytime = true
    surface.daytime = dark and 0.5 or 0
  end
  for name, run in pairs({
    stop = function() speed = 0 end, slow = function() speed = 0.04 end, go = function() speed = 0.04 end, fast = function() speed = 0.12 end,
    night = function() light(true) end, day = function() light(false) end,
  }) do
    commands.remove_command(name)                       -- another scene may have it
    commands.add_command(name, "For looking at the trains", run)
  end

  local start, shots = game.tick, 0
  script.on_nth_tick(1, function(e)                     -- not on_tick: the hidden test runner needs that one
    for _, cars in ipairs(trains) do
      if cars[1].valid and not cars[1].get_driver() then cars[1].train.speed = speed end
    end
    -- Pictures of our wagons as they go round, in script-output/entity-art-train.
    local since = e.tick - start
    if since >= 60 and since % 100 == 0 and shots < 12 and trains[1][3].valid then
      shots = shots + 1
      game.take_screenshot({ surface = surface, position = trains[1][shots % 2 + 2].position, resolution = { 1300, 1000 }, zoom = 2,
        path = ("entity-art-train/%02d.png"):format(shots), show_entity_info = false, show_gui = false, force_render = true })
    end
    if since == 180 then player.print("Type /stop, /slow, /fast, /night or /day. Close the game when you've seen enough.") end
  end)
end
