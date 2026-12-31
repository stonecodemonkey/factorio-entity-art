-- Three wagons that wear our art. Each starts as the game's cargo wagon, for its size, couplings and sounds.
-- They only roll: there is no roboport and no generator in them yet.
-- The files in art/ are written by scripts/wagon_sprites.py and scripts/heavy_sprites.py.
local wagons = require("art.wagons")
local heavy_haul = require("art.heavy-haul")
local graphics = "__entity-art-trains__/graphics/"

local function add(name, icon, pictures, wheels, changes)
  local wagon = table.deepcopy(data.raw["cargo-wagon"]["cargo-wagon"])
  wagon.name = name
  wagon.icon = graphics .. icon
  wagon.minable.result = name
  wagon.pictures = { rotated = pictures }
  wagon.wheels = { rotated = wheels }
  wagon.horizontal_doors = nil
  wagon.vertical_doors = nil
  wagon.factoriopedia_simulation = nil
  wagon.allow_manual_color = false
  for key, value in pairs(changes or {}) do wagon[key] = value end
  data:extend({
    wagon,
    { type = "item-with-entity-data", name = name, icon = wagon.icon, subgroup = "train-transport", stack_size = 5, place_result = name },
    {
      type = "recipe",
      name = name,
      enabled = true,
      energy_required = 1,
      ingredients = { { type = "item", name = "iron-plate", amount = 10 } },
      results = { { type = "item", name = name, amount = 1 } },
    },
  })
end

add("entity-art-roboport-wagon", "wagon-roboport-icon.png", wagons.roboport, wagons.wheels)
add("entity-art-generator-wagon", "wagon-generator-icon.png", wagons.generator, wagons.wheels)

-- The heavy-haul diesel: one wagon, 17 tiles long. Its two "wheels" are half wagons, which the game turns
-- along the rails about the pivots, 14 tiles apart. See docs/heavy-haul.md for the numbers.
add("entity-art-heavy-haul-wagon", "heavy-haul-icon.png", heavy_haul.beam, heavy_haul.half, {
  joint_distance = 14,
  connection_distance = 3,
  collision_box = { { -0.6, -8.5 }, { 0.6, 8.5 } },
  selection_box = { { -1, -8.5 }, { 1, 8.5 } },
})
