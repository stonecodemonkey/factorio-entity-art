-- Do the wagons couple and roll like the game's own? Run in a hidden game, which draws nothing.
local loop = require("__entity-art-trains__/loop")
local ROBOPORT, GENERATOR = "entity-art-roboport-wagon", "entity-art-generator-wagon"

local tests = {}

for label, names in pairs({
  ["generator behind"] = { "locomotive", ROBOPORT, GENERATOR, "cargo-wagon" },
  ["generator in front"] = { "locomotive", GENERATOR, ROBOPORT },
}) do
  tests["wagons couple and go all the way round a loop, " .. label] = function(t)
    local rails, closed = loop.lay(t.surface, t.player.force, -15, -15)
    t.ok(closed, "the loop isn't closed")
    local cars = loop.train(t.surface, t.player.force, 11, -15, names)
    local train = cars[1].train
    t.equal(#train.carriages, #names, "coupled cars")
    cars[1].insert({ name = "rocket-fuel", count = 5 })
    local seen, sectors = {}, 0
    for tick = 1, 1250 do
      t.after(tick, function()
        train.speed = 0.2
        local sector = math.floor(cars[2].orientation * 16)
        if not seen[sector] then seen[sector] = true; sectors = sectors + 1 end
      end)
    end
    t.after(1251, function()
      t.equal(#cars[1].train.carriages, #names, "still coupled")
      t.equal(sectors, 16, "sixteenths of a full turn seen")
      t.note(#rails .. " rails")
    end)
  end
end

return tests
