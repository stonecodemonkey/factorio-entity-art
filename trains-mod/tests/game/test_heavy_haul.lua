-- Does the long wagon stay coupled to ordinary cars, round two loops, both ways? Run in a hidden game, which draws nothing.
local loop = require("__entity-art-trains__/loop")
local HEAVY = "entity-art-heavy-haul-wagon"

local tests = {}

for track, half in pairs({ ["a plain loop"] = false, ["a loop with S-bends"] = loop.LONG }) do
  for way, speed in pairs({ forwards = 0.5, backwards = -0.5, ["at top speed"] = 1.2 }) do
    tests["heavy-haul wagon on " .. track .. ", " .. way] = function(t)
      local _, closed = loop.lay(t.surface, t.player.force, -21, -15, half or nil)
      t.ok(closed, "the loop isn't closed")
      local cars = { t.surface.create_entity({ name = "locomotive", position = { 13, -15 }, direction = defines.direction.east, force = t.player.force }) }
      cars[2] = loop.couple(t.surface, t.player.force, HEAVY, cars[1], 12)
      cars[3] = loop.couple(t.surface, t.player.force, "cargo-wagon", cars[2], 12)
      t.equal(#cars[1].train.carriages, 3, "coupled cars")
      local broke
      local seen, sectors = {}, 0
      for tick = 1, 800 do
        t.after(tick, function()
          if broke then return end
          for k = 1, 3 do
            if not cars[k].valid then broke = "car " .. k .. " was destroyed at tick " .. tick; return end
          end
          cars[1].train.speed = speed
          local sector = math.floor(cars[2].orientation * 16)
          if not seen[sector] then seen[sector] = true; sectors = sectors + 1 end
        end)
      end
      t.after(801, function()
        t.ok(not broke, broke)
        if broke then return end
        t.equal(#cars[1].train.carriages, 3, "still coupled")
        t.equal(sectors, 16, "sixteenths of a full turn seen")
      end)
    end
  end
end

return tests
